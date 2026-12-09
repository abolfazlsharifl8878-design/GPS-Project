from fastapi import FastAPI
from pydantic import BaseModel
import datetime
from fastapi.responses import HTMLResponse

app = FastAPI(
    title="GPS Project",
    description="Consent-based location sharing",
    version="1.0.0"
)

latest_location = {
    "latitude": None,
    "longitude": None,
    "time": None
}

class LocationData(BaseModel):
    latitude: float
    longitude: float

@app.get("/")
def home():
    return {"project": "GPS-Project", "status": "online"}

@app.post("/update_location")
def update_location(data: LocationData):
    latest_location["latitude"] = data.latitude
    latest_location["longitude"] = data.longitude
    latest_location["time"] = str(datetime.datetime.now())
    return {"status": "success"}

@app.get("/location")
def get_location():
    return latest_location

@app.get("/map", response_class=HTMLResponse)
def get_map():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>نقشه موقعیت</title>
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <style>#map { height: 80vh; width: 100%; }</style>
    </head>
    <body style="margin:0;">
        <div id="map"></div>
        <script>
            var map = L.map('map').setView([35.6892, 51.3890], 10);
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);
            var marker = L.marker([35.6892, 51.3890]).addTo(map);
            
            function fetchLocation() {
                fetch('/location')
                    .then(response => response.json())
                    .then(data => {
                        if(data.latitude && data.longitude) {
                            var newLatLng = new L.LatLng(data.latitude, data.longitude);
                            marker.setLatLng(newLatLng);
                            map.panTo(newLatLng);
                        }
                    });
            }
            setInterval(fetchLocation, 3000);
            fetchLocation();
        </script>
    </body>
    </html>
    """

# این بخش جدید برای گوشی است
@app.get("/share", response_class=HTMLResponse)
def get_share_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ارسال موقعیت</title>
        <style>
            body { font-family: sans-serif; text-align: center; padding: 50px 20px; background-color: #f4f4f9; }
            button { padding: 15px 30px; font-size: 18px; border: none; border-radius: 8px; cursor: pointer; margin: 10px; width: 80%; max-width: 300px; }
            #startBtn { background-color: #28a745; color: white; }
            #stopBtn { background-color: #dc3545; color: white; display: none; }
            #status { margin-top: 20px; font-size: 16px; color: #333; }
        </style>
    </head>
    <body>
        <h2>اشتراک‌گذاری موقعیت</h2>
        <p>با زدن دکمه زیر، موقعیت شما ارسال می‌شود.</p>
        
        <button id="startBtn" onclick="startSharing()">شروع اشتراک‌گذاری</button>
        <button id="stopBtn" onclick="stopSharing()">توقف اشتراک‌گذاری</button>
        
        <div id="status">وضعیت: متوقف</div>

        <script>
            var watchId = null;

            function startSharing() {
                if (navigator.geolocation) {
                    document.getElementById('status').innerText = "وضعیت: در حال دریافت موقعیت...";
                    document.getElementById('startBtn').style.display = 'none';
                    document.getElementById('stopBtn').style.display = 'inline-block';

                    // دریافت موقعیت هر ۵ ثانیه یک‌بار
                    watchId = navigator.geolocation.watchPosition(
                        sendLocation, 
                        showError, 
                        { enableHighAccuracy: true, maximumAge: 0, timeout: 5000 }
                    );
                } else {
                    document.getElementById('status').innerText = "خطا: مرورگر شما از موقعیت‌یاب پشتیبانی نمی‌کند.";
                }
            }

            function stopSharing() {
                if (watchId !== null) {
                    navigator.geolocation.clearWatch(watchId);
                    watchId = null;
                }
                document.getElementById('status').innerText = "وضعیت: متوقف شد.";
                document.getElementById('startBtn').style.display = 'inline-block';
                document.getElementById('stopBtn').style.display = 'none';
            }

            function sendLocation(position) {
                var lat = position.coords.latitude;
                var lon = position.coords.longitude;
                
                fetch('/update_location', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ latitude: lat, longitude: lon })
                })
                .then(response => {
                    if(response.ok) {
                        document.getElementById('status').innerText = "وضعیت: موقعیت با موفقیت ارسال شد. (" + lat + ", " + lon + ")";
                    }
                })
                .catch(error => {
                    document.getElementById('status').innerText = "خطا در ارسال به سرور.";
                });
            }

            function showError(error) {
                document.getElementById('status').innerText = "خطا در دریافت موقعیت. لطفاً دسترسی GPS را بررسی کنید.";
            }
        </script>
    </body>
    </html>
    """
