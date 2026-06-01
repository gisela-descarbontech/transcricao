"""
Script para transcrever vídeos de uma playlist do YouTube usando Whisper.
Requisitos: pip install openai-whisper yt-dlp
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


def baixar_audios(playlist_url, pasta_saida="audios"):
    """Baixa o áudio de todos os vídeos da playlist."""
    os.makedirs(pasta_saida, exist_ok=True)

    print("Baixando áudios da playlist...")
    comando = [
        "yt-dlp",
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", os.path.join(pasta_saida, "%(playlist_index)s - %(title)s.%(ext)s"),
        "--yes-playlist",
        playlist_url,
    ]

    resultado = subprocess.run(comando, capture_output=False)
    if resultado.returncode != 0:
        print("Erro ao baixar áudios. Verifique a URL e tente novamente.")
        sys.exit(1)

    # Retorna lista de arquivos mp3 ordenados
    arquivos = sorted([
        os.path.join(pasta_saida, f)
        for f in os.listdir(pasta_saida)
        if f.endswith(".mp3")
    ])
    return arquivos


def transcrever_audios(arquivos_audio, modelo="base", pasta_saida="transcricoes"):
    """Transcreve cada áudio usando Whisper e salva em .txt."""
    os.makedirs(pasta_saida, exist_ok=True)

    print(f"\nCarregando modelo Whisper '{modelo}'...")
    model = whisper.load_model(modelo)

    for i, arquivo in enumerate(arquivos_audio, 1):
        nome = os.path.splitext(os.path.basename(arquivo))[0]
        print(f"\n[{i}/{len(arquivos_audio)}] Transcrevendo: {nome}")

        resultado = model.transcribe(arquivo, language="pt")
        texto = resultado["text"]

        arquivo_saida = os.path.join(pasta_saida, f"{nome}.txt")
        with open(arquivo_saida, "w", encoding="utf-8") as f:
            f.write(texto)

        print(f"  Salvo em: {arquivo_saida}")

    # Gera arquivo consolidado com todas as transcrições
    arquivo_completo = os.path.join(pasta_saida, "transcricao_completa.txt")
    with open(arquivo_completo, "w", encoding="utf-8") as f:
        for arquivo in arquivos_audio:
            nome = os.path.splitext(os.path.basename(arquivo))[0]
            arquivo_txt = os.path.join(pasta_saida, f"{nome}.txt")
            if os.path.exists(arquivo_txt):
                f.write(f"{'='*60}\n")
                f.write(f"{nome}\n")
                f.write(f"{'='*60}\n\n")
                with open(arquivo_txt, "r", encoding="utf-8") as txt:
                    f.write(txt.read())
                f.write("\n\n")

    print(f"\nTranscrição completa salva em: {arquivo_completo}")


def main():
    if len(sys.argv) < 2:
        print("Uso: python transcrever_playlist.py <URL_DA_PLAYLIST> [modelo]")
        print()
        print("Modelos disponíveis (maior = mais preciso, mais lento):")
        print("  tiny    - Mais rápido, menos preciso")
        print("  base    - Bom equilíbrio (padrão)")
        print("  small   - Mais preciso")
        print("  medium  - Bem preciso")
        print("  large   - Máxima precisão (requer mais RAM/GPU)")
        sys.exit(1)

    playlist_url = sys.argv[1]
    modelo = sys.argv[2] if len(sys.argv) > 2 else "base"

    print(f"Playlist: {playlist_url}")
    print(f"Modelo Whisper: {modelo}")
    print()

    # Passo 1: Baixar áudios
    arquivos = baixar_audios(playlist_url)
    print(f"\n{len(arquivos)} áudio(s) baixado(s).")

    # Passo 2: Transcrever
    transcrever_audios(arquivos, modelo=modelo)

    print("\nProcesso concluído!")


if __name__ == "__main__":
    main()
