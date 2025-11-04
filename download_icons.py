import os
import requests

icons = {
    "add.png": "https://cdn-icons-png.flaticon.com/512/1828/1828817.png",
    "edit.png": "https://cdn-icons-png.flaticon.com/512/1159/1159633.png",
    "delete.png": "https://cdn-icons-png.flaticon.com/512/1214/1214428.png",
    "pdf.png": "https://cdn-icons-png.flaticon.com/512/337/337946.png",
    "print.png": "https://cdn-icons-png.flaticon.com/512/1055/1055683.png"
}


if not os.path.exists('icons'):
    os.makedirs('icons')

for filename, url in icons.items():
    response = requests.get(url)
    with open(os.path.join('icons', filename), 'wb') as f:
        f.write(response.content)