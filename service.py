import win32serviceutil
import win32service
import win32event
import servicemanager
import socket
import sys
import os
from waitress import serve
from app import create_app

class RyanHUBService(win32serviceutil.ServiceFramework):
    _svc_name_ = "RyanHUBService"
    _svc_display_name_ = "Ryan HUB Service"
    _svc_description_ = "Runs the Ryan HUB Flask application."

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        socket.setdefaulttimeout(60)
        self.log('Service initialized')

    def log(self, msg):
        import datetime
        with open("c:\\Users\\Ryan.martins\\Documents\\VSCODE\\RyanHUB\\service_debug.log", "a") as f:
            f.write(f"{datetime.datetime.now()}: {msg}\n")

    def SvcStop(self):
        self.log('Service stopping...')
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)
        self.log('Service stopped signal sent.')

    def SvcDoRun(self):
        self.log('Service starting...')
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                              servicemanager.PYS_SERVICE_STARTED,
                              (self._svc_name_, ''))
        
        # Change directory to the script's location
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        self.log(f'CWD: {os.getcwd()}')

        # Start the server in a separate thread
        import threading
        self.server_thread = threading.Thread(target=self.run_server)
        self.server_thread.daemon = True
        self.server_thread.start()
        
        self.log('Server thread started. Waiting for stop signal...')
        
        # Wait for the stop signal
        win32event.WaitForSingleObject(self.hWaitStop, win32event.INFINITE)
        self.log('Stop signal received.')

    def run_server(self):
        try:
            self.log('Creating app...')
            app = create_app()
            self.log('Starting waitress serve...')
            serve(app, host='127.0.0.1', port=5010)
        except Exception as e:
            self.log(f'Error in server thread: {e}')
            import traceback
            self.log(traceback.format_exc())

if __name__ == '__main__':
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(RyanHUBService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(RyanHUBService)
