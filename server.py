from fastapi import FastAPI
from pydantic import BaseModel
import datetime
from fastapi.responses import HTMLResponse

app = FastAPI(
    title="GPS Project",
    description="Consent-based location sharing",
    version="1.0.0"
)

# دیکشنری برای ذخیره آخرین موقعیت
latest_location = {
    "latitude": None,
    "longitude": None,
    "time": None
}

# ساختار داده‌ای که گوشی می‌فرستد
class LocationData(BaseModel):
    latitude: float
    longitude: float

@app.get("/")
def home():
    return {
        "project": "GPS-Project",
        "status": "online"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

# مسیر دریافت موقعیت (گوشی اینجا می‌فرستد)
@app.post("/update_location")
def update_location(data: LocationData):
    latest_location["latitude"] = data.latitude
    latest_location["longitude"] = data.longitude
    latest_location["time"] = str(datetime.datetime.now())
    return {"status": "success", "message": "Location updated"}

# مسیر مشاهده موقعیت به صورت متن (داده‌های خام)
@app.get("/location")
def get_location():
    return latest_location

# مسیر مشاهده موقعیت روی نقشه
@app.get("/map", response_class=HTMLResponse)
def get_map():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>نقشه موقعیت</title>
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <style>#map { height: 600px; width: 100%; }</style>
    </head>
    <body>
        <h2>موقعیت لحظه‌ای</h2>
        <div id="map"></div>
        <script>
            var map = L.map('map').setView([35.6892, 51.3890], 10); // پیش‌فرض تهران
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors'
            }).addTo(map);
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
            setInterval(fetchLocation, 5000); // هر ۵ ثانیه آپدیت میشه
            fetchLocation();
        </script>
    </body>
    </html>
    """
