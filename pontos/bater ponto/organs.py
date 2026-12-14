import os
import re
import shutil
import sys
from datetime import datetime

# Desenvolvido Por : Daniel Lauterbach Martins

EXTENSOES_FOTO = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp", ".tif", ".tiff")


def obter_pasta_atual() -> str:
    """Retorna a pasta onde o executavel (.exe) ou script (.py) esta localizado."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def obter_data_foto(caminho_arquivo: str) -> datetime:
    # 1. Tenta ler data EXIF original (se Pillow estiver instalado)
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS

        with Image.open(caminho_arquivo) as img:
            exif = img.getexif()
            if exif:
                for tag_id, valor in exif.items():
                    nome_tag = TAGS.get(tag_id, tag_id)
                    if nome_tag in ("DateTimeOriginal", "DateTimeDigitized", "DateTime") and valor:
                        return datetime.strptime(str(valor).strip(), "%Y:%m:%d %H:%M:%S")
    except Exception:
        pass

    # 2. Tenta extrair data do nome do arquivo (ex: 2026-11-24 ou 20261124)
    nome = os.path.basename(caminho_arquivo)
    match_iso = re.search(r"(20\d{2})[-_](\d{2})[-_](\d{2})", nome)
    if match_iso:
        ano, mes, dia = map(int, match_iso.groups())
        try:
            return datetime(ano, mes, dia)
        except ValueError:
            pass

    match_compacta = re.search(r"(20\d{2})(\d{2})(\d{2})", nome)
    if match_compacta:
        ano, mes, dia = map(int, match_compacta.groups())
        try:
            return datetime(ano, mes, dia)
        except ValueError:
            pass

    # 3. Usa a data de modificacao do arquivo no PC
    timestamp = os.path.getmtime(caminho_arquivo)
    return datetime.fromtimestamp(timestamp)


def organizar_pasta_local(pasta_fotos: str) -> None:
    if not pasta_fotos or not os.path.isdir(pasta_fotos):
        print("Pasta invalida.")
        return

    movidas = 0

    for item in os.listdir(pasta_fotos):
        caminho_completo = os.path.join(pasta_fotos, item)
        if not os.path.isfile(caminho_completo):
            continue
        if not item.lower().endswith(EXTENSOES_FOTO):
            continue

        data = obter_data_foto(caminho_completo)
        nome_pasta = data.strftime("%Y-%m-%d")
        pasta_destino = os.path.join(pasta_fotos, nome_pasta)
        os.makedirs(pasta_destino, exist_ok=True)

        destino_arquivo = os.path.join(pasta_destino, item)
        if os.path.abspath(caminho_completo) != os.path.abspath(destino_arquivo):
            shutil.move(caminho_completo, destino_arquivo)
            movidas += 1
            print(f"{item} -> {nome_pasta}/")

    print(f"\nPronto! {movidas} foto(s) organizada(s) em: {pasta_fotos}")
    print("-" * 45)
    print("Development by Daniel Lauterbach Martins")


if __name__ == "__main__":
    pasta_atual = obter_pasta_atual()
    organizar_pasta_local(pasta_atual)
    input("\nPressione Enter para sair...")