import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import yt_dlp
from yt_dlp.utils import DownloadError
import time

# ----------  CONFIG  ----------
COOKIE_FILE = "cookies.txt"
DEFAULT_OUT = os.path.join(os.path.expanduser("~"), "Music")

# ----------  COLORS  ----------
class Colors:
    BG = "#1e1e1e"
    CARD_BG = "#2d2d2d"
    WHITE_BOX = "#ffffff"
    ACCENT = "#00d4aa"
    ACCENT_HOVER = "#00c299"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#888888"
    TERMINAL_TEXT = "#000000"
    TERMINAL_GREEN = "#00aa00"
    TERMINAL_RED = "#cc0000"
    TERMINAL_BLUE = "#0066cc"

class MinimalYTDownloader(tk.Tk):
    def __init__(self):
        super().__init__()
        self.setup_window()
        self.create_interface()
        self.terminal_buffer = []
        
    def setup_window(self):
        self.title("YouTube MP3 Downloader")
        self.configure(bg=Colors.BG)
        self.resizable(True, True)
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.winfo_screenheight() // 2) - (750 // 2) # Also update this for centering
        self.geometry(f"800x750+{x}+{y}") # Increased height from 600 to 750

    def create_interface(self):
        # Main container
        main_frame = tk.Frame(self, bg=Colors.BG)
        main_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Title
        title_frame = tk.Frame(main_frame, bg=Colors.BG)
        title_frame.pack(fill='x', pady=(0, 40))
        
        title_label = tk.Label(title_frame, text="🎵 YouTube MP3 Downloader", 
                              bg=Colors.BG, fg=Colors.TEXT_PRIMARY, 
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(side='left')
        
        subtitle_label = tk.Label(title_frame, text="Download playlists and liked videos as MP3", 
                                 bg=Colors.BG, fg=Colors.TEXT_SECONDARY, 
                                 font=('Segoe UI', 11))
        subtitle_label.pack(side='left', padx=(15, 0), pady=(8, 0))
        
        # URL Input Section
        self.create_url_section(main_frame)
        
        # Output Folder Section  
        self.create_folder_section(main_frame)

        # Download Button
        self.create_download_button(main_frame)
        
        # Terminal Output Box
        self.create_terminal_box(main_frame)
        
        

    def create_url_section(self, parent):
        url_frame = tk.Frame(parent, bg=Colors.BG)
        url_frame.pack(fill='x', pady=(0, 30))
        
        # Title with icon
        title_frame = tk.Frame(url_frame, bg=Colors.BG)
        title_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(title_frame, text="🔗 Playlist or Liked Videos URL", 
                bg=Colors.BG, fg=Colors.TEXT_PRIMARY, 
                font=('Segoe UI', 14, 'bold')).pack(side='left')
        
        # Subtitle
        tk.Label(url_frame, text="Paste your YouTube playlist or liked videos URL here", 
                bg=Colors.BG, fg=Colors.TEXT_SECONDARY, 
                font=('Segoe UI', 10)).pack(anchor='w', pady=(0, 10))
        
        # URL Entry
        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(url_frame, textvariable=self.url_var, 
                                 bg=Colors.CARD_BG, fg=Colors.TEXT_PRIMARY,
                                 insertbackground=Colors.TEXT_PRIMARY,
                                 relief='flat', bd=0, font=('Segoe UI', 11))
        self.url_entry.pack(fill='x', ipady=12, pady=2)
        self.url_entry.bind('<Return>', lambda e: self.start_download())

    def create_folder_section(self, parent):
        folder_frame = tk.Frame(parent, bg=Colors.BG)
        folder_frame.pack(fill='x', pady=(0, 30))
        
        # Title and Browse button
        header_frame = tk.Frame(folder_frame, bg=Colors.BG)
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="📁 Output Folder", 
                bg=Colors.BG, fg=Colors.TEXT_PRIMARY, 
                font=('Segoe UI', 14, 'bold')).pack(side='left')
        
        browse_btn = tk.Button(header_frame, text="Browse", command=self.browse_folder,
                              bg=Colors.CARD_BG, fg=Colors.TEXT_PRIMARY, 
                              relief='flat', bd=0, padx=20, pady=8,
                              font=('Segoe UI', 10), cursor='hand2')
        browse_btn.pack(side='right')
        
        # Subtitle
        tk.Label(folder_frame, text="Choose where to save your MP3 files", 
                bg=Colors.BG, fg=Colors.TEXT_SECONDARY, 
                font=('Segoe UI', 10)).pack(anchor='w', pady=(0, 10))
        
        # Path display
        self.folder_var = tk.StringVar(value=DEFAULT_OUT)
        path_label = tk.Label(folder_frame, textvariable=self.folder_var, 
                             bg=Colors.BG, fg=Colors.ACCENT, 
                             font=('Segoe UI', 10), anchor='w')
        path_label.pack(anchor='w')

    def create_terminal_box(self, parent):
        # Terminal container
        terminal_frame = tk.Frame(parent, bg=Colors.BG)
        terminal_frame.pack(fill='both', expand=True, pady=(0, 30))
        
        # White terminal box
        self.terminal_container = tk.Frame(terminal_frame, bg=Colors.WHITE_BOX, 
                                          relief='flat', bd=0)
        self.terminal_container.pack(fill='both', expand=True)
        
        # Terminal text area
        text_frame = tk.Frame(self.terminal_container, bg=Colors.WHITE_BOX)
        text_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Create text widget with scrollbar
        self.terminal_text = tk.Text(text_frame, wrap='word', 
                                    bg=Colors.WHITE_BOX, fg=Colors.TERMINAL_TEXT,
                                    relief='flat', bd=0, 
                                    font=('Consolas', 10),
                                    insertbackground=Colors.TERMINAL_TEXT,
                                    selectbackground='#e6e6e6')
        
        scrollbar = tk.Scrollbar(text_frame, orient='vertical', 
                               command=self.terminal_text.yview,
                               bg=Colors.WHITE_BOX, troughcolor=Colors.WHITE_BOX)
        self.terminal_text.configure(yscrollcommand=scrollbar.set)
        
        self.terminal_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Configure text tags for colored output
        self.terminal_text.tag_configure('success', foreground=Colors.TERMINAL_GREEN, font=('Consolas', 10, 'bold'))
        self.terminal_text.tag_configure('error', foreground=Colors.TERMINAL_RED, font=('Consolas', 10, 'bold'))
        self.terminal_text.tag_configure('info', foreground=Colors.TERMINAL_BLUE, font=('Consolas', 10, 'bold'))
        self.terminal_text.tag_configure('normal', foreground=Colors.TERMINAL_TEXT)
        
        # Initial message
        self.write_terminal("YouTube MP3 Downloader Terminal", "info")
        self.write_terminal("=" * 50, "normal")
        self.write_terminal("Ready to download. Paste a URL and click DOWNLOAD.", "normal")
        self.write_terminal("", "normal")

    def create_download_button(self, parent):
        # Simple button at the bottom
        self.download_btn = tk.Button(parent, text="DOWNLOAD", 
                                     command=self.start_download,
                                     bg="#00d4aa", fg="white",
                                     font=('Arial', 12, 'bold'),
                                     padx=30, pady=10)
        self.download_btn.pack(side='bottom', pady=20)

    def browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_var.get(),
                                        title="Select Download Folder")
        if folder:
            self.folder_var.set(folder)
            self.write_terminal(f"Output folder changed to: {folder}", "info")

    def write_terminal(self, message, tag="normal"):
        """Write message to terminal with timestamp and formatting"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        self.terminal_text.configure(state='normal')
        
        if tag == "info":
            self.terminal_text.insert('end', f"[{timestamp}] INFO: ", 'info')
        elif tag == "success":
            self.terminal_text.insert('end', f"[{timestamp}] SUCCESS: ", 'success')
        elif tag == "error":
            self.terminal_text.insert('end', f"[{timestamp}] ERROR: ", 'error')
        else:
            self.terminal_text.insert('end', f"[{timestamp}] ", 'normal')
        
        self.terminal_text.insert('end', f"{message}\n", tag)
        self.terminal_text.configure(state='disabled')
        self.terminal_text.see('end')
        
        # Force update display
        self.update_idletasks()

    def write_terminal_live(self, message):
        """Write live streaming message without timestamp"""
        self.terminal_text.configure(state='normal')
        self.terminal_text.insert('end', f"{message}\n", 'normal')
        self.terminal_text.configure(state='disabled')
        self.terminal_text.see('end')
        self.update_idletasks()

    def start_download(self):
        url = self.url_var.get().strip()
        
        if not url:
            messagebox.showwarning("Input Required", "Please paste a YouTube URL first.")
            return
        
        if not os.path.isfile(COOKIE_FILE):
            self.write_terminal(f"Cookies file not found: {os.path.abspath(COOKIE_FILE)}", "error")
            messagebox.showerror("Cookies Missing", 
                               f"Place your exported cookies.txt file in:\n{os.path.abspath(COOKIE_FILE)}")
            return
        
        # Clear terminal and start
        self.clear_terminal()
        self.write_terminal("Download process initiated", "info")
        self.write_terminal(f"URL: {url}", "normal")
        self.write_terminal(f"Output directory: {self.folder_var.get()}", "normal")
        self.write_terminal("Initializing yt-dlp...", "normal")
        
        # Disable button
        self.download_btn.configure(text="⏳ DOWNLOADING...", state='disabled', 
                                   bg=Colors.TEXT_SECONDARY)
        
        # Start download thread
        threading.Thread(target=self._download_worker, args=(url,), daemon=True).start()

    def clear_terminal(self):
        """Clear the terminal output"""
        self.terminal_text.configure(state='normal')
        self.terminal_text.delete(1.0, 'end')
        self.terminal_text.configure(state='disabled')

    def _download_worker(self, url):
        """Download worker with live terminal output"""
        try:
            output_path = self.folder_var.get()
            os.makedirs(output_path, exist_ok=True)
            
            outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")
            
            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": outtmpl,
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "320",
                }],
                "noplaylist": False,
                "cookiefile": COOKIE_FILE,
                "progress_hooks": [self._progress_hook],
                "quiet": False,
                "no_warnings": False,
            }
            
            self.write_terminal("Fetching playlist information...", "info")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # First get info
                try:
                    info = ydl.extract_info(url, download=False)
                    if 'entries' in info:
                        total_videos = len(list(info['entries']))
                        self.write_terminal(f"Found {total_videos} videos in playlist", "success")
                    else:
                        self.write_terminal("Single video detected", "info")
                except Exception as e:
                    self.write_terminal(f"Warning during info extraction: {str(e)}", "error")
                
                self.write_terminal("Starting download...", "info")
                self.write_terminal("-" * 60, "normal")
                
                # Start actual download
                ydl.download([url])
            
            self.write_terminal("-" * 60, "normal")
            self.write_terminal("All downloads completed successfully!", "success")
            self.write_terminal("Opening output folder...", "info")
            
            # Open folder
            try:
                os.startfile(output_path)  # Windows
            except AttributeError:
                try:
                    import subprocess
                    subprocess.call(["open", output_path])  # macOS
                except:
                    subprocess.call(["xdg-open", output_path])  # Linux
                    
        except DownloadError as e:
            self.write_terminal(f"Download failed: {str(e)}", "error")
        except Exception as e:
            self.write_terminal(f"Unexpected error: {str(e)}", "error")
        finally:
            # Reset button
            self.download_btn.configure(text="⬇ DOWNLOAD", state='normal', 
                                       bg=Colors.ACCENT)

    def _progress_hook(self, d):
        """Progress hook for live updates"""
        if d["status"] == "downloading":
            filename = os.path.basename(d.get('filename', 'Unknown'))
            percent = d.get('_percent_str', '0%').strip()
            speed = d.get('_speed_str', '').strip()
            
            # Create progress line
            progress_line = f"Downloading: {filename} [{percent}]"
            if speed:
                progress_line += f" @ {speed}"
            
            # Update terminal (overwrite last line for live effect)
            self.terminal_text.configure(state='normal')
            
            # If last line was a progress update, replace it
            last_line = self.terminal_text.get("end-2l", "end-1l").strip()
            if "Downloading:" in last_line and "[" in last_line and "]" in last_line:
                self.terminal_text.delete("end-2l", "end-1l")
            
            self.terminal_text.insert('end', f"{progress_line}\n", 'normal')
            self.terminal_text.configure(state='disabled')
            self.terminal_text.see('end')
            self.update_idletasks()
            
        elif d["status"] == "finished":
            filename = os.path.basename(d['filename'])
            self.write_terminal(f"✓ Completed: {filename}", "success")

if __name__ == "__main__":
    app = MinimalYTDownloader()
    app.mainloop()