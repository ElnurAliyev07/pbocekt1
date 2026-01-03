def check_media_type_by_extension(url):
# Expanded video extensions
    video_extensions = {
        ".mp4", ".mov", ".avi", ".mkv", ".flv", ".webm", ".wmv", ".3gp", 
        ".mpeg", ".mpg", ".m4v", ".ts", ".m2ts", ".vob", ".f4v", ".rm", 
        ".rmvb", ".asf", ".divx", ".ogv", ".hevc"
    }

    # Expanded image extensions
    image_extensions = {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".svg", 
        ".ico", ".heic", ".heif", ".raw", ".psd", ".ai", ".eps", ".pdf", 
        ".cr2", ".orf", ".nef", ".arw", ".dng", ".rw2", ".k25"
    }


    for ext in video_extensions:
        if url.lower().endswith(ext):
            return "video"

    for ext in image_extensions:
        if url.lower().endswith(ext):
            return "image"

    return "Bilinmeyen tür"

# Örnek kullanım
url = "https://example.com/sample-image.jpg"
print(check_media_type_by_extension(url))  # Çıktı: Resim
