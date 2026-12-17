"""Publicação no YouTube pela Data API v3 (o caminho oficial; automatizar o Studio viola os Termos).

Travas de segurança:
- só publica no canal de `plataformas.youtube.canal` do perfil (confere a conta autenticada);
- `video`, `liberar` e `atualizar` só simulam, a menos que recebam --confirmar;
- sem "privacidade" no JSON, o vídeo sobe privado;
- vídeo "public" sobe privado, recebe capa, legenda e playlist, espera o processamento e só então vira público;
  se algo falhar, fica privado até o `liberar`;
- o ID enviado fica gravado no JSON e impede envio duplicado.

Formato do JSON do vídeo (o script grava o resultado em "resultado"):
{
  "arquivo": "final/video_v2.mp4",            # relativo ao JSON ou absoluto
  "titulo": "...", "descricao": "...", "tags": ["..."],
  "categoria": 22,                            # padrão: plataformas.youtube.categoria do perfil
  "privacidade": "private",                   # private | unlisted | public
  "publicar_em": null,                        # ISO 8601 com fuso, ex. "2027-01-10T12:00:00-03:00" (agenda)
  "feito_para_criancas": false, "conteudo_sintetico": false, "insercao_paga": false,
  "thumbnail": "publicacao/capa.jpg",         # opcional
  "legenda": "final/video_v2.srt",            # opcional
  "playlists": ["PL..."]                      # opcional
}

Credenciais: <pasta de credenciais>/youtube/client_secret.json (criado pelo criador) e token.json (gerado no auth).
"""
from __future__ import annotations

import datetime
import json
import os
import sys
import time
from pathlib import Path

from . import config

ESCOPOS = [
    "https://www.googleapis.com/auth/youtube.force-ssl",      # vídeos, playlists, legendas, capas, comentários
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/yt-analytics.readonly",  # métricas
]


class ErroPublicacao(RuntimeError):
    pass


def pasta() -> Path:
    return config.credenciais_dir() / "youtube"


def _google():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
        from googleapiclient.http import MediaFileUpload
    except ImportError as e:
        raise ErroPublicacao("Bibliotecas do Google ausentes. Instale com: pip install \"kit-criador[youtube]\"") from e
    return Request, Credentials, InstalledAppFlow, build, HttpError, MediaFileUpload


def credenciais():
    Request, Credentials, InstalledAppFlow, *_ = _google()
    tok, segredo = pasta() / "token.json", pasta() / "client_secret.json"
    cred = Credentials.from_authorized_user_file(str(tok), ESCOPOS) if tok.exists() else None
    if cred and cred.expired and cred.refresh_token:
        try:
            cred.refresh(Request())
        except Exception:
            print("Autorização vencida (app em modo Teste vence em 7 dias); abrindo o navegador...", flush=True)
            cred = None
    if not cred or not cred.valid:
        if not segredo.exists():
            raise ErroPublicacao(f"Falta {segredo}. Siga skills/publicar/references/configurar_youtube_api.md.")
        fluxo = InstalledAppFlow.from_client_secrets_file(str(segredo), ESCOPOS)
        cred = fluxo.run_local_server(port=0, prompt="consent",
                                      authorization_prompt_message="Escolha o canal certo na janela do Google.")
    tok.parent.mkdir(parents=True, exist_ok=True)
    tok.write_text(cred.to_json(), encoding="utf-8")
    try:
        os.chmod(tok, 0o600)
    except OSError:
        pass
    return cred


def yt():
    *_, build, _, _ = _google()
    return build("youtube", "v3", credentials=credenciais(), cache_discovery=False)


def canal_esperado(perfil: dict) -> str:
    c = (perfil.get("plataformas", {}).get("youtube", {}).get("canal") or "").lower()
    if not c.startswith("@"):
        raise ErroPublicacao("Defina plataformas.youtube.canal (o @ do canal) no perfil antes de publicar.")
    return c


def confere_canal(y, perfil: dict) -> dict:
    c = y.channels().list(part="snippet,statistics,status", mine=True).execute()["items"][0]
    handle = (c["snippet"].get("customUrl") or "").lower()
    if handle != canal_esperado(perfil):
        raise ErroPublicacao(f"Autenticado no canal {c['snippet']['title']} ({handle}), mas o perfil pede "
                             f"{canal_esperado(perfil)}. Apague {pasta() / 'token.json'} e rode 'criador youtube auth'.")
    return c


# ---------- metadados ----------
def carrega(caminho: Path) -> dict:
    m = json.loads(caminho.read_text(encoding="utf-8"))
    base = caminho.resolve().parent
    for k in ("arquivo", "thumbnail", "legenda"):
        if m.get(k) and not Path(m[k]).is_absolute():
            cand = [base / m[k], base.parent / m[k]]
            m[k] = str(next((c for c in cand if c.exists()), cand[0]))
    return m


def grava(caminho: Path, m_original: dict, resultado: dict) -> None:
    m_original["resultado"] = resultado
    caminho.write_text(json.dumps(m_original, ensure_ascii=False, indent=1), encoding="utf-8")


def valida(m: dict) -> list[str]:
    erros = []
    if not m.get("titulo"):
        erros.append("falta título")
    elif len(m["titulo"]) > 100:
        erros.append(f"título com {len(m['titulo'])} caracteres (máx. 100)")
    if "<" in m.get("titulo", "") or ">" in m.get("titulo", ""):
        erros.append("título com < ou >")
    if len(m.get("descricao", "")) > 5000:
        erros.append(f"descrição com {len(m['descricao'])} caracteres (máx. 5000)")
    tags = m.get("tags", [])
    if sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1) > 500:
        erros.append("tags passam de 500 caracteres")
    if m.get("privacidade", "private") not in ("private", "unlisted", "public"):
        erros.append("privacidade deve ser private, unlisted ou public")
    for k in ("arquivo", "thumbnail", "legenda"):
        if m.get(k) and not os.path.exists(m[k]):
            erros.append(f"{k} não encontrado: {m[k]}")
    if not m.get("arquivo"):
        erros.append("falta 'arquivo'")
    if m.get("publicar_em"):
        try:
            quando = datetime.datetime.fromisoformat(m["publicar_em"])
            if quando.tzinfo is None:
                erros.append("publicar_em precisa de fuso (ex.: -03:00)")
            elif quando <= datetime.datetime.now(datetime.timezone.utc):
                erros.append(f"publicar_em já passou: {m['publicar_em']}")
        except ValueError:
            erros.append(f"publicar_em inválido: {m['publicar_em']}")
    return erros


def corpo(m: dict, perfil: dict) -> dict:
    idioma = perfil.get("criador", {}).get("idioma", "pt-BR")
    cat = m.get("categoria") or perfil.get("plataformas", {}).get("youtube", {}).get("categoria") or 22
    snippet = {"title": m["titulo"], "description": m.get("descricao", ""), "tags": m.get("tags", []),
               "categoryId": str(cat), "defaultLanguage": idioma, "defaultAudioLanguage": idioma}
    status = {"privacyStatus": m.get("privacidade", "private"),
              "selfDeclaredMadeForKids": bool(m.get("feito_para_criancas", False)),
              "containsSyntheticMedia": bool(m.get("conteudo_sintetico", False))}
    if m.get("publicar_em"):
        status["privacyStatus"] = "private"      # a API só agenda vídeo privado
        q = datetime.datetime.fromisoformat(m["publicar_em"]).astimezone(datetime.timezone.utc)
        status["publishAt"] = q.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return {"snippet": snippet, "status": status,
            "paidProductPlacementDetails": {"hasPaidProductPlacement": bool(m.get("insercao_paga", False))}}


def publica_na_hora(m: dict) -> bool:
    return m.get("privacidade") == "public" and not m.get("publicar_em")


def resumo_envio(m: dict, perfil: dict) -> str:
    b = corpo(m, perfil)
    modo = (f"agendado para {m['publicar_em']}" if m.get("publicar_em")
            else "privado → público depois do processamento" if publica_na_hora(m) else b["status"]["privacyStatus"])
    tam = os.path.getsize(m["arquivo"]) / 1e9 if os.path.exists(m.get("arquivo", "")) else 0
    return "\n".join([
        f"Canal: {canal_esperado(perfil)}",
        f"Arquivo: {m['arquivo']} ({tam:.2f} GB)",
        f"Título: {m['titulo']}",
        f"Visibilidade: {modo}",
        f"Capa: {m.get('thumbnail') or '—'} · Legenda: {m.get('legenda') or '—'} · Playlists: {m.get('playlists') or '—'}",
        f"Descrição: {len(m.get('descricao', ''))} caracteres · Tags: {', '.join(m.get('tags', [])) or '—'}",
    ])


# ---------- comandos ----------
def cmd_auth(perfil: dict) -> None:
    y = yt()
    c = y.channels().list(part="snippet,statistics", mine=True).execute()["items"][0]
    s = c["statistics"]
    print(f"Canal autenticado: {c['snippet']['title']} {c['snippet'].get('customUrl')} | "
          f"{s.get('subscriberCount')} inscritos, {s.get('videoCount')} vídeos")
    if (c["snippet"].get("customUrl") or "").lower() != canal_esperado(perfil):
        print(f"ATENÇÃO: o perfil pede {canal_esperado(perfil)}. Apague o token.json e autorize escolhendo o canal certo.")


def cmd_canal(perfil: dict) -> None:
    y = yt()
    c = confere_canal(y, perfil)
    print(f"Canal {c['snippet']['title']} ({c['id']}) — confere com o perfil.")
    pls = y.playlists().list(part="snippet,contentDetails,status", mine=True, maxResults=50).execute().get("items", [])
    print("Playlists:")
    for p in pls:
        print(f"  {p['id']} | {p['snippet']['title']} | {p['contentDetails']['itemCount']} itens")
    up = y.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    itens = y.playlistItems().list(part="contentDetails", playlistId=up, maxResults=10).execute().get("items", [])
    if itens:
        ids = ",".join(i["contentDetails"]["videoId"] for i in itens)
        print("Últimos envios:")
        for v in y.videos().list(part="snippet,status,statistics", id=ids).execute()["items"]:
            print(f"  {v['id']} | {v['snippet']['publishedAt'][:10]} | {v['status']['privacyStatus']} | "
                  f"{v['statistics'].get('viewCount')} views | {v['snippet']['title']}")


def _envia(y, m: dict, perfil: dict) -> str:
    *_, HttpError, MediaFileUpload = _google()
    media = MediaFileUpload(m["arquivo"], chunksize=32 * 1024 * 1024, resumable=True)
    b = corpo(m, perfil)
    if publica_na_hora(m):
        b["status"]["privacyStatus"] = "private"
    req = y.videos().insert(part="snippet,status,paidProductPlacementDetails", body=b, media_body=media,
                            notifySubscribers=True)
    resp, falhas, ult = None, 0, -10.0
    while resp is None:
        try:
            st, resp = req.next_chunk()
            if st and st.progress() * 100 - ult >= 5:
                ult = st.progress() * 100
                print(f"  envio {ult:.0f}%", flush=True)
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and falhas < 8:
                falhas += 1
                time.sleep(2 ** falhas)
                continue
            raise
        except (ConnectionError, TimeoutError, OSError):
            if falhas < 8:
                falhas += 1
                time.sleep(2 ** falhas)
                continue
            raise
    return resp["id"]


def _extras(y, vid: str, m: dict, res: dict, perfil: dict) -> None:
    *_, HttpError, MediaFileUpload = _google()
    idioma = perfil.get("criador", {}).get("idioma", "pt-BR")
    if m.get("thumbnail"):
        try:
            y.thumbnails().set(videoId=vid, media_body=MediaFileUpload(m["thumbnail"])).execute()
            res["thumbnail"] = "ok"
        except HttpError as e:
            res["thumbnail"] = f"falhou: {e}"
    if m.get("legenda"):
        try:
            y.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": idioma, "name": idioma,
                                                                  "isDraft": False}},
                                media_body=MediaFileUpload(m["legenda"], mimetype="application/octet-stream")).execute()
            res["legenda"] = "ok"
        except HttpError as e:
            res["legenda"] = f"falhou: {e}"
    for pl in m.get("playlists", []):
        try:
            _poe_na_playlist(y, pl, vid)
            res.setdefault("playlists", []).append(pl)
        except HttpError as e:
            res.setdefault("playlists_falha", []).append(f"{pl}: {e}")


def _poe_na_playlist(y, pl: str, vid: str) -> None:
    *_, HttpError, _ = _google()
    item = {"snippet": {"playlistId": pl, "position": 0, "resourceId": {"kind": "youtube#video", "videoId": vid}}}
    try:
        y.playlistItems().insert(part="snippet", body=item).execute()
    except HttpError as e:
        if "manualSortRequired" not in str(e):
            raise
        item["snippet"].pop("position")
        y.playlistItems().insert(part="snippet", body=item).execute()


def _libera(y, m: dict, res: dict, perfil: dict, espera_max_min: int = 120) -> None:
    falhas = [k for k in ("thumbnail", "legenda") if str(res.get(k, "ok")).startswith("falhou")]
    if res.get("playlists_falha"):
        falhas.append("playlists")
    if falhas:
        res["liberado"] = f"NÃO: {', '.join(falhas)} falhou; o vídeo segue privado"
        print(res["liberado"] + ". Corrija e rode 'criador youtube liberar <json> --confirmar'.", flush=True)
        return
    vid, ini = res["video_id"], time.time()
    while True:
        st = y.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        if st.get("uploadStatus") == "processed":
            break
        if st.get("uploadStatus") in ("failed", "rejected", "deleted"):
            raise ErroPublicacao(f"Processamento do YouTube: {st.get('uploadStatus')}. O vídeo segue privado.")
        if time.time() - ini > espera_max_min * 60:
            print(f"Processamento passou de {espera_max_min} min; liberando (a qualidade HD termina depois).", flush=True)
            break
        print(f"  aguardando o processamento do YouTube ({st.get('uploadStatus')})...", flush=True)
        time.sleep(60)
    b = corpo(m, perfil)
    b["status"]["privacyStatus"] = "public"
    y.videos().update(part="status", body={"id": vid, "status": b["status"]}).execute()
    res["liberado"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    print(f"Público: https://youtu.be/{vid}", flush=True)


def cmd_video(caminho: Path, perfil: dict, confirmar: bool) -> None:
    original = json.loads(caminho.read_text(encoding="utf-8"))
    if original.get("resultado", {}).get("video_id"):
        raise ErroPublicacao(f"Já enviado: {original['resultado']['video_id']}. Para mudar use 'atualizar'.")
    m = carrega(caminho)
    erros = valida(m)
    if erros:
        raise ErroPublicacao("Metadados inválidos:\n  " + "\n  ".join(erros))
    print(resumo_envio(m, perfil))
    if not confirmar:
        print("\nSIMULAÇÃO: nada foi enviado. Com o ok do criador, rode de novo com --confirmar.")
        return
    y = yt()
    confere_canal(y, perfil)
    vid = _envia(y, m, perfil)
    res = {"video_id": vid, "url": f"https://youtu.be/{vid}", "enviado_em": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    grava(caminho, original, res)                       # grava já: evita envio duplicado
    _extras(y, vid, m, res, perfil)
    grava(caminho, original, res)
    if publica_na_hora(m):
        _libera(y, m, res, perfil)
        grava(caminho, original, res)
    print(json.dumps(res, ensure_ascii=False))


def cmd_liberar(caminho: Path, perfil: dict, confirmar: bool) -> None:
    original = json.loads(caminho.read_text(encoding="utf-8"))
    res = original.get("resultado", {})
    if not res.get("video_id"):
        raise ErroPublicacao("Este JSON ainda não foi enviado.")
    if not confirmar:
        print(f"SIMULAÇÃO: tornaria público https://youtu.be/{res['video_id']} depois de refazer o que falhou. "
              "Rode com --confirmar.")
        return
    m = carrega(caminho)
    y = yt()
    confere_canal(y, perfil)
    refazer = dict(m)
    refazer["thumbnail"] = m.get("thumbnail") if str(res.get("thumbnail", "")).startswith("falhou") else None
    refazer["legenda"] = m.get("legenda") if str(res.get("legenda", "")).startswith("falhou") else None
    refazer["playlists"] = [p.split(":")[0] for p in res.pop("playlists_falha", [])]
    _extras(y, res["video_id"], refazer, res, perfil)
    _libera(y, m, res, perfil)
    grava(caminho, original, res)


def cmd_atualizar(caminho: Path, perfil: dict, confirmar: bool) -> None:
    original = json.loads(caminho.read_text(encoding="utf-8"))
    res = original.get("resultado", {})
    if not res.get("video_id"):
        raise ErroPublicacao("Este JSON ainda não foi enviado.")
    m = carrega(caminho)
    if not confirmar:
        print(f"SIMULAÇÃO: atualizaria título, descrição, tags e capa de https://youtu.be/{res['video_id']}:\n"
              + resumo_envio(m, perfil) + "\nRode com --confirmar.")
        return
    *_, MediaFileUpload = _google()
    y = yt()
    confere_canal(y, perfil)
    b = corpo(m, perfil)
    atual = y.videos().list(part="status", id=res["video_id"]).execute()["items"][0]["status"]
    if atual.get("privacyStatus") == "public":
        b["status"].pop("publishAt", None)
        b["status"]["privacyStatus"] = "public"
    y.videos().update(part="snippet,status", body={"id": res["video_id"], "snippet": b["snippet"],
                                                   "status": b["status"]}).execute()
    if m.get("thumbnail"):
        y.thumbnails().set(videoId=res["video_id"], media_body=MediaFileUpload(m["thumbnail"])).execute()
        res["thumbnail"] = "ok"
    res["atualizado_em"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    grava(caminho, original, res)
    print("atualizado", res["video_id"])


def cmd_comentarios(perfil: dict, dias: int = 14) -> None:
    """Comentários dos últimos <dias> dias sem resposta do canal. Só lê: responder é ação do criador."""
    y = yt()
    meu = confere_canal(y, perfil)["id"]
    desde = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=dias)).isoformat()
    pend, tok = [], None
    while True:
        r = y.commentThreads().list(part="snippet,replies", allThreadsRelatedToChannelId=meu, maxResults=100,
                                    order="time", pageToken=tok, textFormat="plainText").execute()
        velhos = False
        for t in r.get("items", []):
            top = t["snippet"]["topLevelComment"]["snippet"]
            if top["publishedAt"] < desde:
                velhos = True
                continue
            if top.get("authorChannelId", {}).get("value") == meu:
                continue
            resp = (t.get("replies") or {}).get("comments", [])
            if any(c["snippet"].get("authorChannelId", {}).get("value") == meu for c in resp):
                continue
            pend.append((top["publishedAt"], t["snippet"].get("videoId"), top["textDisplay"]))
        tok = r.get("nextPageToken")
        if velhos or not tok:
            break
    print(f"{len(pend)} comentário(s) sem resposta nos últimos {dias} dias:")
    for quando, vid, texto in sorted(pend):
        print(f"- {quando[:16].replace('T', ' ')} · https://youtu.be/{vid}\n    \"{texto[:300]}\"")


def main_cli(acao: str, args, perfil: dict) -> int:
    try:
        if acao == "auth":
            cmd_auth(perfil)
        elif acao == "canal":
            cmd_canal(perfil)
        elif acao == "video":
            cmd_video(Path(args.json), perfil, args.confirmar)
        elif acao == "liberar":
            cmd_liberar(Path(args.json), perfil, args.confirmar)
        elif acao == "atualizar":
            cmd_atualizar(Path(args.json), perfil, args.confirmar)
        elif acao == "comentarios":
            cmd_comentarios(perfil, args.dias)
    except ErroPublicacao as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    return 0
