"""
Script para transcrever vídeo do YouTube e salvar na pasta Alura.
"""

import os
import subprocess
import whisper
import sys

# Adiciona ffmpeg ao PATH caso tenha sido instalado via winget
_ffmpeg_winget = os.path.join(
    os.environ.get("LOCALAPPDATA", ""),
    "Microsoft", "WinGet", "Packages",
    "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe",
    "ffmpeg-8.1.1-full_build", "bin"
)
if os.path.isdir(_ffmpeg_winget):
    os.environ["PATH"] = _ffmpeg_winget + os.pathsep + os.environ["PATH"]


PASTA_SAIDA = "Alura"
VIDEOS = [
    "https://www.youtube.com/watch?v=e_xyhqqAcZI",
    "https://www.youtube.com/watch?v=3M80UbEio3s",
    "https://www.youtube.com/watch?v=TtJbcdY4xJg",
    "https://www.youtube.com/watch?v=KoIwZV9J_Xk",
]


def baixar_audio(url, pasta):
    """Baixa o áudio do vídeo."""
    os.makedirs(pasta, exist_ok=True)

    # Verifica quais mp3 já existem antes do download
    existentes = set(f for f in os.listdir(pasta) if f.endswith(".mp3"))

    print("Baixando áudio do vídeo...")
    comando = [
        "yt-dlp",
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", os.path.join(pasta, "%(title)s.%(ext)s"),
        url,
    ]

    resultado = subprocess.run(comando)
    if resultado.returncode != 0:
        print("Erro ao baixar áudio. Pulando...")
        return []

    # Retorna apenas os novos arquivos mp3
    novos = [
        os.path.join(pasta, f)
        for f in os.listdir(pasta)
        if f.endswith(".mp3") and f not in existentes
    ]
    return novos


def transcrever(arquivos_audio, pasta, modelo="base"):
    """Transcreve os áudios usando Whisper."""
    print(f"\nCarregando modelo Whisper '{modelo}'...")
    model = whisper.load_model(modelo)

    for i, arquivo in enumerate(arquivos_audio, 1):
        nome = os.path.splitext(os.path.basename(arquivo))[0]
        print(f"\n[{i}/{len(arquivos_audio)}] Transcrevendo: {nome}")

        resultado = model.transcribe(arquivo, language="pt")
        texto = resultado["text"]

        arquivo_saida = os.path.join(pasta, f"{nome}.txt")
        with open(arquivo_saida, "w", encoding="utf-8") as f:
            f.write(texto)

        print(f"  Salvo em: {arquivo_saida}")


def main():
    print(f"Total de vídeos: {len(VIDEOS)}")
    print(f"Pasta de saída: {PASTA_SAIDA}")
    print()

    os.makedirs(PASTA_SAIDA, exist_ok=True)

    todos_arquivos = []
    for i, url in enumerate(VIDEOS, 1):
        print(f"\n{'='*50}")
        print(f"Vídeo {i}/{len(VIDEOS)}: {url}")
        print(f"{'='*50}")
        arquivos = baixar_audio(url, PASTA_SAIDA)
        todos_arquivos.extend(arquivos)

    # Se não baixou nada novo, pega todos os mp3 da pasta (já baixados antes)
    if not todos_arquivos:
        todos_arquivos = sorted([
            os.path.join(PASTA_SAIDA, f)
            for f in os.listdir(PASTA_SAIDA)
            if f.endswith(".mp3")
        ])

    print(f"\n{len(todos_arquivos)} áudio(s) para transcrever.")

    # Filtra apenas os que ainda não têm .txt correspondente
    a_transcrever = []
    for arq in todos_arquivos:
        nome = os.path.splitext(os.path.basename(arq))[0]
        txt = os.path.join(PASTA_SAIDA, f"{nome}.txt")
        if not os.path.exists(txt):
            a_transcrever.append(arq)

    if not a_transcrever:
        print("Todos os áudios já foram transcritos!")
    else:
        print(f"{len(a_transcrever)} áudio(s) pendente(s) de transcrição.")
        transcrever(a_transcrever, PASTA_SAIDA, modelo="base")

    print("\nConcluído! Verifique a pasta 'Alura'.")


if __name__ == "__main__":
    main()
