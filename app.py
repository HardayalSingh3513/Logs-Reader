import http.server
import socketserver
import json
import win32evtlog

PORT = 8000

class LogBackendHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # API endpoint: provide raw log data in JSON format
        if self.path == '/api/logs':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*') # Prevents browser CORS blocks
            self.end_headers()
            
            # Fetch windows live logs
            hand = win32evtlog.OpenEventLog("localhost", "System")
            flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ
            events = win32evtlog.ReadEventLog(hand, flags, 0)
            
            log_data = []
            for event in events[:50]: # Grabs the latest 50 live events
                msg = ", ".join(event.StringInserts) if event.StringInserts else "No detailed message"
                log_data.append({
                    "timestamp": str(event.TimeGenerated),
                    "source": str(event.SourceName),
                    "event_id": int(event.EventID),
                    "message": str(msg)
                })
                
            # Convert python data to JSON string and send
            self.wfile.write(json.dumps(log_data).encode('utf-8'))
        else:
            # Serve the regular index.html or other local assets
            super().do_GET()

# Run the server
if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), LogBackendHandler) as httpd:
        print(f"Backend active: Go to http://localhost:{PORT}/index.html in your browser.")
        print("Press Ctrl+C inside this terminal window to stop the server.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down backend server.")
