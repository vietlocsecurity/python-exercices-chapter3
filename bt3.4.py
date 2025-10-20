#Bài 4. Tệp nén là một loại lưu trữ chứa một hoặc nhiều tệp đã bị giảm kích thước.
#Nén tập tin trong các hệ điều hành hiện đại thường khá đơn giản. Viết chương trình nén và giải nén tệp bằng Python
# compress_tool.py
import argparse
import os
import sys
import shutil
from pathlib import Path

SUPPORTED_FORMATS = ["zip", "gztar", "bztar", "xztar", "tar"]

def safe_default_output_name(src: Path, fmt: str) -> Path:
    """
    Tạo tên tệp đầu ra mặc định dựa trên tên nguồn và định dạng.
    Ví dụ:
      - fmt='zip'   -> <src>.zip
      - fmt='gztar' -> <src>.tar.gz
    """
    base = src.resolve()
    root = base.parent / base.stem
    # shutil.make_archive yêu cầu "base_name" KHÔNG có phần mở rộng
    # Nó sẽ tự thêm .zip, .tar.gz, ...
    return root

def ensure_format(fmt: str):
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Định dạng không hỗ trợ: {fmt}. Hỗ trợ: {', '.join(SUPPORTED_FORMATS)}"
        )

def compress(src: Path, out: Path | None, fmt: str, overwrite: bool = False) -> Path:
    ensure_format(fmt)
    if not src.exists():
        raise FileNotFoundError(f"Không tìm thấy nguồn: {src}")

    base_name = safe_default_output_name(src, fmt) if out is None else Path(out)
    # Nếu người dùng truyền vào đường dẫn có đuôi, bỏ đuôi để make_archive tự sinh đúng hậu tố
    base_name_no_ext = base_name
    # Nếu truyền như /path/archive.zip thì cắt ".zip" để make_archive tự thêm
    for ext in [".zip", ".tar.gz", ".tgz", ".tar.bz2", ".tbz2", ".tar.xz", ".txz", ".tar"]:
        if str(base_name).endswith(ext):
            base_name_no_ext = Path(str(base_name)[: -len(ext)])
            break

    # Xác định file đầu ra cuối cùng để xử lý overwrite
    def final_output_path():
        suffix = {
            "zip": ".zip",
            "gztar": ".tar.gz",
            "bztar": ".tar.bz2",
            "xztar": ".tar.xz",
            "tar": ".tar",
        }[fmt]
        return Path(str(base_name_no_ext) + suffix)

    out_file = final_output_path()
    if out_file.exists():
        if not overwrite:
            raise FileExistsError(
                f"Đầu ra đã tồn tại: {out_file}. Thêm --overwrite để ghi đè."
            )
        else:
            out_file.unlink()

    # Nếu là thư mục: root_dir là thư mục cha, base_dir là tên thư mục (để không ghi cả đường dẫn dài)
    if src.is_dir():
        archive = shutil.make_archive(
            base_name=str(base_name_no_ext),
            format=fmt,
            root_dir=str(src.parent),
            base_dir=str(src.name),
        )
    else:
        # Nếu là tệp, ta nén bằng cách đặt root_dir = thư mục chứa và base_dir = tên tệp
        archive = shutil.make_archive(
            base_name=str(base_name_no_ext),
            format=fmt,
            root_dir=str(src.parent),
            base_dir=str(src.name),
        )
    return Path(archive)

def decompress(archive: Path, dest: Path | None = None, overwrite: bool = False) -> Path:
    if not archive.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp nén: {archive}")

    # Nếu không chỉ định đích, giải nén vào thư mục cùng tên
    if dest is None:
        # Thư mục đích mặc định cùng cấp, tên là stem của tệp (bỏ các đuôi .zip/.tar.*)
        name = archive.name
        for ext in [".zip", ".tar.gz", ".tgz", ".tar.bz2", ".tbz2", ".tar.xz", ".txz", ".tar"]:
            if name.endswith(ext):
                name = name[: -len(ext)]
                break
        dest = archive.parent / name

    dest = dest.resolve()

    if dest.exists():
        if not overwrite:
            # Nếu đã tồn tại, tránh ghi đè ngầm
            raise FileExistsError(
                f"Thư mục đích đã tồn tại: {dest}. Thêm --overwrite hoặc chọn -d thư mục khác."
            )
        # Cho phép ghi đè: xóa thư mục đích trước
        if dest.is_dir():
            shutil.rmtree(dest)
        else:
            dest.unlink()

    dest.mkdir(parents=True, exist_ok=True)
    shutil.unpack_archive(str(archive), extract_dir=str(dest))
    return dest

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Công cụ nén / giải nén (zip, tar.gz, tar.bz2, tar.xz) dùng thư viện chuẩn Python."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_comp = sub.add_parser("compress", help="Nén tệp hoặc thư mục")
    p_comp.add_argument("src", type=Path, help="Đường dẫn tệp/thư mục nguồn")
    p_comp.add_argument(
        "-o", "--output", type=Path,
        help="Đường dẫn tệp đầu ra (có thể có hoặc không có phần mở rộng). "
             "Nếu bỏ trống, mặc định tạo cùng tên với nguồn."
    )
    p_comp.add_argument(
        "-f", "--format", default="zip", choices=SUPPORTED_FORMATS,
        help="Định dạng nén (mặc định: zip)"
    )
    p_comp.add_argument(
        "--overwrite", action="store_true",
        help="Ghi đè nếu tệp đầu ra đã tồn tại"
    )

    p_decomp = sub.add_parser("decompress", help="Giải nén tệp nén")
    p_decomp.add_argument("archive", type=Path, help="Đường dẫn tệp nén (zip/tar.*)")
    p_decomp.add_argument(
        "-d", "--dest", type=Path,
        help="Thư mục đích. Nếu bỏ trống, mặc định tạo thư mục cùng tên với tệp nén."
    )
    p_decomp.add_argument(
        "--overwrite", action="store_true",
        help="Ghi đè nếu thư mục đích đã tồn tại"
    )

    return parser.parse_args(argv)

def main(argv=None):
    args = parse_args(argv)
    try:
        if args.command == "compress":
            out = compress(args.src, args.output, args.format, args.overwrite)
            print(f"✅ Đã nén vào: {out}")
        elif args.command == "decompress":
            dest = decompress(args.archive, args.dest, args.overwrite)
            print(f"✅ Đã giải nén vào: {dest}")
    except Exception as e:
        print(f"❌ Lỗi: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
