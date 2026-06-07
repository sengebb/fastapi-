from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
import paho.mqtt.client as mqtt

app = FastAPI(title="A端-消息发送")

# =========公共MQTT配置（不用改IP，topic后缀随便改数字防干扰）=========
MQTT_BROKER = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_TOPIC = "chat/sms_user12366" # 自定义后缀，独一无二
client_a = mqtt.Client(client_id="client_a_001")

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("A服务：公共MQTT连接成功！")

client_a.on_connect = on_connect
client_a.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
client_a.loop_start() # 后台维持MQTT心跳

# 发送页面
html_send = """
<!DOCTYPE html>
<html>
<body style="padding:30px;font-size:18px;">
    <h2>【A聊天窗口｜发消息】</h2>
    <form action="/send" method="post">
        <input name="msg" style="width:350px;padding:8px;font-size:16px" placeholder="输入聊天内容" required>
        <button type="submit" style="padding:8px 20px;margin-left:10px">发送短信消息</button>
    </form>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def index():
    return html_send

@app.post("/send")
async def send_msg(msg: str = Form()):
    client_a.publish(MQTT_TOPIC, payload=msg.encode("utf-8"))
    return f"""
    <p>消息发送成功！内容：{msg}</p>
    <a href="/">返回继续发送</a>
    """

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)