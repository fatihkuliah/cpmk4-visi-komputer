import argparse
from pathlib import Path

from matting.imaging import gray, make_trimap, photo, save, working_image
from matting.report import cut


def main():
    parser = argparse.ArgumentParser(
        description="Siapkan gambar kerja dan anotasi manual."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    preview = commands.add_parser(
        "preview", help="Ekspor citra kerja tanpa menyentuh foto asli."
    )
    preview.add_argument("input", type=Path)
    preview.add_argument("output", type=Path)
    preview.add_argument("--max-side", type=int, default=1200)

    trimap = commands.add_parser(
        "trimap", help="Buat trimap awal dari siluet manual biner."
    )
    trimap.add_argument("input", type=Path)
    trimap.add_argument("output", type=Path)
    trimap.add_argument("--radius", type=int, default=8)

    crop = commands.add_parser(
        "crop", help="Ambil crop 200 × 200 dari citra kerja untuk anotasi alpha."
    )
    crop.add_argument("input", type=Path)
    crop.add_argument("output", type=Path)
    crop.add_argument("--xy", nargs=2, type=int, required=True, metavar=("X", "Y"))
    crop.add_argument("--max-side", type=int, default=1200)

    args = parser.parse_args()
    try:
        if (
            args.input.resolve() == args.output.resolve()
            or args.output.suffix.lower() != ".png"
        ):
            raise ValueError(
                "Simpan hasil sebagai PNG terpisah dari input agar berkas asli tetap utuh."
            )
        if args.command == "trimap":
            result = make_trimap(gray(args.input), args.radius)
        else:
            result = working_image(photo(args.input), args.max_side)
            if args.command == "crop":
                result = cut(result, (*args.xy, 200, 200))
        save(args.output, result)
        print(f"{args.output} — {result.shape[1]} × {result.shape[0]} px")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
