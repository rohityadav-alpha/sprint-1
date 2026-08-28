import sys
import os
import ctypes
import socket
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from flask import Flask, render_template, send_from_directory, request, jsonify
from werkzeug.serving import make_server
from werkzeug.utils import secure_filename
import qrcode
from PIL import Image, ImageTk

# Taskbar icon fix for Windows OS
try:
    myappid = 'mycompany.prousb.filesharer.1.0'
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except Exception:
    pass

# Helper to find files inside PyInstaller bundle
def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# File size conversion helper
def format_size(size_in_bytes):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.2f} PB"

# Flask Server Setup
template_dir = get_resource_path('templates')
flask_app = Flask(__name__, template_folder=template_dir)

SELECTED_FOLDER = ""
server_instance = None
PORT = 8080

# 1. Route: Files list + size info
@flask_app.route('/')
def list_files():
    if not SELECTED_FOLDER or not os.path.exists(SELECTED_FOLDER):
        return "No folder selected on host machine.", 400
    
    file_data = []
    for item in os.listdir(SELECTED_FOLDER):
        item_path = os.path.join(SELECTED_FOLDER, item)
        if os.path.isdir(item_path):
            size_str = "Folder"
            is_folder = True
        else:
            size_bytes = os.path.getsize(item_path)
            size_str = format_size(size_bytes)
            is_folder = False
            
        file_data.append({
            "name": item,
            "size": size_str,
            "is_folder": is_folder
        })
        
    return render_template('index.html', files=file_data)

# 2. Route: File Download
@flask_app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(SELECTED_FOLDER, filename, as_attachment=True)

# 3. Route: File Upload / Drop
@flask_app.route('/upload', methods=['POST'])
def upload_file():
    if not SELECTED_FOLDER:
        return jsonify({"error": "No folder selected"}), 400
    
    uploaded_files = request.files.getlist('files')
    for file in uploaded_files:
        if file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(SELECTED_FOLDER, filename))
            
    return jsonify({"status": "success"})

# 4. Route: File Delete
@flask_app.route('/delete/<filename>', methods=['POST'])
def delete_file(filename):
    file_path = os.path.join(SELECTED_FOLDER, filename)
    if os.path.exists(file_path):
        if os.path.isdir(file_path):
            os.rmdir(file_path)
        else:
            os.remove(file_path)
    return jsonify({"status": "success"})

# 5. Route: File Rename
@flask_app.route('/rename', methods=['POST'])
def rename_file():
    data = request.get_json()
    old_path = os.path.join(SELECTED_FOLDER, data['old_name'])
    new_path = os.path.join(SELECTED_FOLDER, data['new_name'])
    if os.path.exists(old_path):
        os.rename(old_path, new_path)
    return jsonify({"status": "success"})


# Server Thread Class (Instantly stop hone ke liye optimized)
class ServerThread(threading.Thread):
    def __init__(self, app, host, port):
        super().__init__()
        self.daemon = True
        self.server = make_server(host, port, app)
        self.ctx = app.app_context()
        self.ctx.push()

    def run(self):
        try:
            self.server.serve_forever()
        except Exception:
            pass

    def shutdown(self):
        threading.Thread(target=self._force_shutdown, daemon=True).start()

    def _force_shutdown(self):
        try:
            self.server.shutdown()
            self.server.server_close()
        except Exception:
            pass


# Local IP Address Finder
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip


# --- Tkinter GUI Logic ---
def select_folder():
    global SELECTED_FOLDER
    folder = filedialog.askdirectory()
    if folder:
        SELECTED_FOLDER = folder
        lbl_folder.config(text=f"Selected: {folder}")

def start_server():
    global server_instance
    if not SELECTED_FOLDER:
        messagebox.showerror("Error", "Please select a folder first!")
        return

    ip = get_local_ip()
    url = f"http://{ip}:{PORT}"
    
    server_instance = ServerThread(flask_app, '0.0.0.0', PORT)
    server_instance.start()

    # QR Code Generate
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white")
    
    tk_qr = ImageTk.PhotoImage(img_qr)
    lbl_qr.config(image=tk_qr)
    lbl_qr.image = tk_qr

    btn_start.config(state=tk.DISABLED)
    btn_stop.config(state=tk.NORMAL)
    btn_browse.config(state=tk.DISABLED)
    lbl_status.config(text=f"Server Running at:\n{url}", fg="green")

def stop_server():
    global server_instance
    if server_instance:
        server_instance.shutdown()
        server_instance = None

    btn_start.config(state=tk.NORMAL)
    btn_stop.config(state=tk.DISABLED)
    btn_browse.config(state=tk.NORMAL)
    lbl_status.config(text="Server Stopped", fg="red")
    lbl_qr.config(image='')
    lbl_qr.image = None


# GUI Window Setup
root = tk.Tk()
root.title("PROUSB - Local Network File Sharer")
root.geometry("460x450")
root.resizable(False, False)

# Window & Taskbar Icon assign
icon_path = get_resource_path("app.ico")
if os.path.exists(icon_path):
    try:
        root.iconbitmap(icon_path)
    except Exception:
        pass

btn_browse = tk.Button(root, text="Select Folder", command=select_folder, width=15)
btn_browse.pack(pady=8)

lbl_folder = tk.Label(root, text="No folder selected", wraplength=400, fg="gray")
lbl_folder.pack(pady=4)

frame_btns = tk.Frame(root)
frame_btns.pack(pady=5)

btn_start = tk.Button(frame_btns, text="Start Server", command=start_server, bg="#28a745", fg="white", width=12)
btn_start.pack(side=tk.LEFT, padx=5)

btn_stop = tk.Button(frame_btns, text="Stop Server", command=stop_server, bg="#dc3545", fg="white", width=12, state=tk.DISABLED)
btn_stop.pack(side=tk.LEFT, padx=5)

lbl_status = tk.Label(root, text="Server Stopped", fg="red", font=("Arial", 10, "bold"), justify=tk.CENTER)
lbl_status.pack(pady=8)

lbl_qr = tk.Label(root)
lbl_qr.pack(pady=5)

root.protocol("WM_DELETE_WINDOW", lambda: (stop_server(), root.destroy()))
root.mainloop()