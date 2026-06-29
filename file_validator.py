"""
文件上传安全验证模块
支持扩展名白名单 + MIME类型双重验证
"""
import os
from werkzeug.exceptions import BadRequest
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {
    'image': ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'svg'],
    'document': ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'rtf', 'csv'],
    'data': ['csv', 'json', 'xml', 'yaml', 'yml'],
    'archive': ['zip', 'rar', '7z', 'tar', 'gz'],
}

ALLOWED_MIME_TYPES = {
    'image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/bmp',
    'image/svg+xml',
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'text/plain', 'application/rtf', 'text/csv',
    'application/json', 'application/xml', 'text/xml',
    'application/x-yaml', 'text/yaml',
    'application/zip', 'application/x-rar-compressed', 'application/x-7z-compressed',
    'application/x-tar', 'application/gzip',
}

DANGEROUS_EXTENSIONS = [
    'exe', 'bat', 'cmd', 'com', 'msi', 'ps1', 'vbs', 'js', 'jar',
    'sh', 'bash', 'py', 'php', 'asp', 'aspx', 'jsp', 'cgi',
    'dll', 'so', 'dylib', 'scr', 'pif', 'app', 'deb', 'rpm',
]

MAGIC_NUMBERS = {
    b'\xff\xd8\xff': 'image/jpeg',
    b'\x89PNG\r\n\x1a\n': 'image/png',
    b'GIF87a': 'image/gif',
    b'GIF89a': 'image/gif',
    b'BM': 'image/bmp',
    b'RIFF': 'image/webp',
    b'%PDF-': 'application/pdf',
    b'PK\x03\x04': 'application/zip',
    b'Rar!\x1a\x07': 'application/x-rar-compressed',
    b'7z\xbc\xaf\x27\x1c': 'application/x-7z-compressed',
}


def _detect_mime_from_header(file_path):
    """通过文件头检测 MIME 类型"""
    try:
        with open(file_path, 'rb') as f:
            header = f.read(16)
        for magic, mime in MAGIC_NUMBERS.items():
            if header.startswith(magic):
                return mime
    except Exception:
            pass
    return None


class FileValidator:
    """文件验证器"""

    def __init__(self, allowed_categories=None, max_size=10 * 1024 * 1024):
        self.allowed_categories = allowed_categories or list(ALLOWED_EXTENSIONS.keys())
        self.allowed_exts = self._build_allowed_extensions()
        self.max_size = max_size

    def _build_allowed_extensions(self):
        exts = []
        for cat in self.allowed_categories:
            exts.extend(ALLOWED_EXTENSIONS.get(cat, []))
        return exts

    def validate_extension(self, filename):
        if not filename:
            raise BadRequest("文件名不能为空")

        ext = os.path.splitext(filename)[1].lower().lstrip('.')

        if ext in DANGEROUS_EXTENSIONS:
            raise BadRequest(f"禁止上传可执行文件: {ext}")

        if ext not in self.allowed_exts:
            raise BadRequest(
                f"不允许的文件扩展名: {ext}。允许: {', '.join(self.allowed_exts)}"
            )

        return ext

    def validate_size(self, file_size):
        if file_size > self.max_size:
            raise BadRequest(f"文件大小超过限制: {file_size / 1024 / 1024:.1f}MB > {self.max_size / 1024 / 1024:.0f}MB")

    def validate_mime_type(self, file_path, ext):
        detected_mime = _detect_mime_from_header(file_path)
        if detected_mime and detected_mime not in ALLOWED_MIME_TYPES:
            raise BadRequest(
                f"文件内容与类型不符，检测到: {detected_mime}"
            )
        return detected_mime

    def validate_file(self, file_obj, filename):
        ext = self.validate_extension(filename)

        import tempfile
        temp_dir = tempfile.gettempdir()
        safe_name = secure_filename(filename) or 'upload.tmp'
        temp_path = os.path.join(temp_dir, f"upload_check_{os.getpid()}_{safe_name}")

        try:
            file_obj.save(temp_path)
            file_size = os.path.getsize(temp_path)
            self.validate_size(file_size)
            mime_type = self.validate_mime_type(temp_path, ext)

            return {
                'ext': ext,
                'mime_type': mime_type,
                'size': file_size,
                'temp_path': temp_path,
                'valid': True,
            }
        except BadRequest:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            raise
        except Exception:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            raise

    def cleanup(self, temp_path):
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


def create_validator(categories=None, max_size=10 * 1024 * 1024):
    """创建文件验证器"""
    return FileValidator(allowed_categories=categories, max_size=max_size)
