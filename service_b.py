from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import paho.mqtt.client as mqtt

app = FastAPI(title="B端-自动刷新接收")

# 必须和 service_a.py 里的配置完全一样！
MQTT_BROKER = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_TOPIC = "chat/sms_user12366"

# 缓存收到的消息
recv_msg = "等待消息..."

# MQTT 回调
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("B服务：连接公共MQTT成功，已订阅主题")
        client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    global recv_msg
    recv_msg = msg.payload.decode("utf-8")
    print("B收到消息：" + recv_msg)

# 初始化 MQTT 客户端
client_b = mqtt.Client(client_id="client_b_002")
client_b.on_connect = on_connect
client_b.on_message = on_message
client_b.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
client_b.loop_start()

# 生成HTML页面（彻底去掉所有复杂格式）
@app.get("/", response_class=HTMLResponse)
async def index():
    html_str = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>B端自动接收</title>
    <style>
        body {padding:30px; font-size:18px;}
        .msg-box {padding:15px; border:1px solid #ccc; min-height:80px; color:#0066cc;}
    </style>
</head>
<body>
    <h2>【B端 自动接收窗口】</h2>
    <div class="msg-box">最新消息：%s</div>

    <script>
    setInterval(function(){
        window.location.reload();
    }, 1000);
    </script>
</body>
</html>
    """ % recv_msg
    return html_str

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)