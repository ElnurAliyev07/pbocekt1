from django.core.files.base import ContentFile
from rest_framework import serializers
import base64
import uuid
import re


class Base64FileField(serializers.FileField):
    """
    Görseller veya diğer dosyalar için Base64 formatını destekleyen bir özel alan.
    """
    
    def to_internal_value(self, data):
        # Base64 formatı kontrolü
        if isinstance(data, str) and self._is_base64_data(data):
            try:
                # Base64 kodunu ve dosya türünü ayıkla
                header, encoded = data.split(';base64,')
                
                # MIME type'ı çıkar ve uzantıyı belirle
                mime_type = header.replace('data:', '')
                ext = self._get_file_extension(mime_type)
                
                # Base64'ü decode et
                decoded_file = base64.b64decode(encoded)
                
                # Unique dosya adı ile ContentFile oluştur
                filename = f'{uuid.uuid4()}.{ext}'
                data = ContentFile(decoded_file, name=filename)
                
            except (ValueError, base64.binascii.Error) as e:
                raise serializers.ValidationError(
                    f"Geçersiz Base64 formatı: {str(e)}"
                )
        
        return super().to_internal_value(data)
    
    def _is_base64_data(self, data_string):
        """Base64 data URL formatını kontrol eder"""
        pattern = r'^data:[a-zA-Z0-9][a-zA-Z0-9\/\+\-]*;base64,'
        return re.match(pattern, data_string) is not None
    
    def _get_file_extension(self, mime_type):
        """MIME type'dan dosya uzantısını çıkarır"""
        mime_to_ext = mime_to_ext = {
            # Görsel Formatları
            'image/jpeg': 'jpg',
            'image/jpg': 'jpg',
            'image/png': 'png',
            'image/gif': 'gif',
            'image/webp': 'webp',
            'image/svg+xml': 'svg',
            'image/bmp': 'bmp',
            'image/tiff': 'tiff',
            'image/tif': 'tif',
            'image/ico': 'ico',
            'image/x-icon': 'ico',
            'image/vnd.microsoft.icon': 'ico',
            'image/avif': 'avif',
            'image/heic': 'heic',
            'image/heif': 'heif',
            'image/jp2': 'jp2',
            'image/jpx': 'jpx',
            'image/jxr': 'jxr',
            'image/x-portable-pixmap': 'ppm',
            'image/x-portable-graymap': 'pgm',
            'image/x-portable-bitmap': 'pbm',
            'image/x-portable-anymap': 'pnm',
            'image/x-xbitmap': 'xbm',
            'image/x-xpixmap': 'xpm',
            
            # Ses Formatları
            'audio/mpeg': 'mp3',
            'audio/mp3': 'mp3',
            'audio/wav': 'wav',
            'audio/wave': 'wav',
            'audio/x-wav': 'wav',
            'audio/aac': 'aac',
            'audio/ogg': 'ogg',
            'audio/opus': 'opus',
            'audio/flac': 'flac',
            'audio/x-flac': 'flac',
            'audio/mp4': 'm4a',
            'audio/x-m4a': 'm4a',
            'audio/webm': 'webm',
            'audio/x-ms-wma': 'wma',
            'audio/amr': 'amr',
            'audio/3gpp': '3gp',
            'audio/x-aiff': 'aiff',
            'audio/aiff': 'aiff',
            'audio/x-au': 'au',
            'audio/basic': 'au',
            'audio/midi': 'mid',
            'audio/x-midi': 'midi',
            'audio/x-mod': 'mod',
            'audio/x-it': 'it',
            'audio/x-s3m': 's3m',
            'audio/x-xm': 'xm',
            
            # Video Formatları
            'video/mp4': 'mp4',
            'video/mpeg': 'mpg',
            'video/quicktime': 'mov',
            'video/x-msvideo': 'avi',
            'video/x-ms-wmv': 'wmv',
            'video/webm': 'webm',
            'video/ogg': 'ogv',
            'video/3gpp': '3gp',
            'video/3gpp2': '3g2',
            'video/x-flv': 'flv',
            'video/x-matroska': 'mkv',
            'video/mp2t': 'ts',
            'video/x-f4v': 'f4v',
            'video/x-m4v': 'm4v',
            'video/divx': 'divx',
            'video/x-ms-asf': 'asf',
            'video/x-ms-wm': 'wm',
            'video/vnd.rn-realvideo': 'rv',
            
            # Doküman Formatları
            'application/pdf': 'pdf',
            'application/msword': 'doc',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
            'application/vnd.ms-excel': 'xls',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'xlsx',
            'application/vnd.ms-powerpoint': 'ppt',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'pptx',
            'application/vnd.oasis.opendocument.text': 'odt',
            'application/vnd.oasis.opendocument.spreadsheet': 'ods',
            'application/vnd.oasis.opendocument.presentation': 'odp',
            'application/rtf': 'rtf',
            'application/x-tex': 'tex',
            'application/x-latex': 'latex',
            'application/postscript': 'ps',
            'application/x-dvi': 'dvi',
            
            # Metin Formatları
            'text/plain': 'txt',
            'text/html': 'html',
            'text/htm': 'htm',
            'text/css': 'css',
            'text/javascript': 'js',
            'text/xml': 'xml',
            'text/csv': 'csv',
            'text/tab-separated-values': 'tsv',
            'text/markdown': 'md',
            'text/x-markdown': 'md',
            'text/x-rst': 'rst',
            'text/x-yaml': 'yaml',
            'text/yaml': 'yml',
            'text/x-log': 'log',
            'text/x-sql': 'sql',
            'text/x-python': 'py',
            'text/x-java': 'java',
            'text/x-c': 'c',
            'text/x-c++': 'cpp',
            'text/x-csharp': 'cs',
            'text/x-php': 'php',
            'text/x-ruby': 'rb',
            'text/x-perl': 'pl',
            'text/x-shellscript': 'sh',
            'text/x-diff': 'diff',
            'text/x-patch': 'patch',
            
            # Arşiv Formatları
            'application/zip': 'zip',
            'application/x-zip-compressed': 'zip',
            'application/x-rar-compressed': 'rar',
            'application/x-rar': 'rar',
            'application/x-7z-compressed': '7z',
            'application/x-tar': 'tar',
            'application/gzip': 'gz',
            'application/x-gzip': 'gz',
            'application/x-bzip2': 'bz2',
            'application/x-xz': 'xz',
            'application/x-lzma': 'lzma',
            'application/x-compress': 'Z',
            'application/x-stuffit': 'sit',
            'application/x-ace-compressed': 'ace',
            'application/x-archive': 'ar',
            'application/x-cpio': 'cpio',
            'application/x-shar': 'shar',
            'application/x-iso9660-image': 'iso',
            'application/x-apple-diskimage': 'dmg',
            
            # Veri Formatları
            'application/json': 'json',
            'application/xml': 'xml',
            'application/x-yaml': 'yaml',
            'application/toml': 'toml',
            'application/x-msgpack': 'msgpack',
            'application/x-protobuf': 'pb',
            'application/x-sqlite3': 'sqlite',
            'application/x-sqlite': 'sqlite',
            'application/vnd.sqlite3': 'sqlite3',
            
            # Font Formatları
            'font/ttf': 'ttf',
            'font/otf': 'otf',
            'font/woff': 'woff',
            'font/woff2': 'woff2',
            'application/font-woff': 'woff',
            'application/font-woff2': 'woff2',
            'application/vnd.ms-fontobject': 'eot',
            'application/font-sfnt': 'ttf',
            'application/x-font-ttf': 'ttf',
            'application/x-font-otf': 'otf',
            
            # Çalışabilir Dosyalar
            'application/x-executable': 'exe',
            'application/x-msdownload': 'exe',
            'application/vnd.microsoft.portable-executable': 'exe',
            'application/x-msdos-program': 'exe',
            'application/x-deb': 'deb',
            'application/x-rpm': 'rpm',
            'application/x-apple-diskimage': 'dmg',
            'application/vnd.debian.binary-package': 'deb',
            'application/x-redhat-package-manager': 'rpm',
            'application/x-msi': 'msi',
            'application/java-archive': 'jar',
            'application/x-java-archive': 'jar',
            'application/vnd.android.package-archive': 'apk',
            'application/x-ios-app': 'ipa',
            
            # CAD ve 3D Formatları
            'application/sla': 'stl',
            'model/stl': 'stl',
            'model/obj': 'obj',
            'model/x3d+xml': 'x3d',
            'model/gltf+json': 'gltf',
            'model/gltf-binary': 'glb',
            'application/x-autocad': 'dwg',
            'image/vnd.dwg': 'dwg',
            'application/dxf': 'dxf',
            'image/vnd.dxf': 'dxf',
            'application/step': 'step',
            'application/x-step': 'stp',
            'model/iges': 'iges',
            'model/x-iges': 'igs',
            
            # Web Formatları
            'application/x-httpd-php': 'php',
            'application/x-javascript': 'js',
            'application/javascript': 'js',
            'application/ecmascript': 'js',
            'text/ecmascript': 'js',
            'application/x-web-app-manifest+json': 'webapp',
            'text/cache-manifest': 'appcache',
            'application/x-chrome-extension': 'crx',
            'application/x-xpinstall': 'xpi',
            'application/vnd.mozilla.xul+xml': 'xul',
            
            # Diğer Özel Formatları
            'application/octet-stream': 'bin',
            'application/x-binary': 'bin',
            'application/mac-binhex40': 'hqx',
            'application/x-uuencode': 'uu',
            'application/x-pkcs12': 'p12',
            'application/pkcs8': 'p8',
            'application/x-x509-ca-cert': 'crt',
            'application/x-pem-file': 'pem',
            'application/pgp-keys': 'pgp',
            'application/pgp-signature': 'sig',
            'application/x-shockwave-flash': 'swf',
            'application/x-director': 'dcr',
            'application/vnd.adobe.air-application-installer-package+zip': 'air',
            'application/x-silverlight-app': 'xap',
            'application/x-ms-application': 'application',
            'application/x-clickonce': 'application',
            
            # E-posta Formatları
            'message/rfc822': 'eml',
            'application/vnd.ms-outlook': 'msg',
            'application/mbox': 'mbox',
            'application/x-mbox': 'mbox',
            
            # Coğrafi Veri Formatları
            'application/vnd.google-earth.kml+xml': 'kml',
            'application/vnd.google-earth.kmz': 'kmz',
            'application/x-esri-shape': 'shp',
            'application/json+geo': 'geojson',
            'application/geo+json': 'geojson',
            'application/vnd.geo+json': 'geojson',
            
            # Blockchain ve Kripto
            'application/x-bitcoin-wallet': 'wallet',
            'application/x-ethereum-wallet': 'json',
            'application/x-cryptocurrency': 'crypto',
        }
        
        return mime_to_ext.get(mime_type, 'bin')  # Bilinmeyen formatlar için 'bin'