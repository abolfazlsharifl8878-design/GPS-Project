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
    return html_content