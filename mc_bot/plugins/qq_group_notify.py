# plugins/qq_group_notify.py
import json
from typing import Optional

from nonebot import get_bot, get_driver
from nonebot.adapters.qq import Bot as QQBot
from nonebot.drivers import URL, ASGIMixin, HTTPServerSetup, Request, Response

driver = get_driver()

async def handle_qq_notify(request: Request) -> Response:
    """
    处理来自 '/qq_group_notify' 端点的 POST 请求，
    并将其作为群聊消息发送。
    """
    try:
        # 1. 使用 request.content 获取请求体的原始 bytes
        #    这是访问请求体数据的官方、跨驱动器兼容的方式。
        raw_body = request.content

        # 2. 安全地将 JSON 数据解析为字典
        if raw_body is None:
            return Response(400, content="请求体不能为空")

        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError:
            return Response(400, content="请求体必须为有效的 JSON 格式")

        group_openid: Optional[str] = data.get("group_openid")
        message: str = data.get("message", "这是一条测试通知")

        # 3. 简单的安全校验（可选，但强烈建议在生产环境中使用）
        token = request.headers.get("Authorization")
        # 请将 'my-secret-token' 替换为你自己的安全令牌
        if token != "Bearer my-secret-token":
            return Response(403, content="访问被禁止：令牌无效")

        # 4. 验证必要字段
        if not group_openid:
            return Response(400, content="缺少必要字段 'group_openid'")

        # 5. 获取 QQ 适配器的 Bot 实例
        bot = get_bot()
        if not isinstance(bot, QQBot):
            return Response(500, content="当前连接的机器人实例不是 QQ 适配器")

        # 6. 调用适配器提供的官方方法发送群消息
        #    请查阅 nonebot-adapter-qq 的文档以确认方法名，
        #    可能是 `send_to_group` 或 `send_group_msg`。
        await bot.send_to_group(group_openid=group_openid, message=message)

        return Response(200, content="群消息已发送")

    except Exception as e:
        # IDE 可能会建议捕获更具体的异常，但这里我们记录所有错误。
        return Response(500, content=f"处理通知时发生服务器内部错误: {e}")

# 注册 HTTP 路由
if isinstance(driver, ASGIMixin):
    # 注意：path 参数必须显式地包装在 URL() 对象中
    driver.setup_http_server(
        HTTPServerSetup(
            path=URL("/qq_group_notify"),  # <-- 修正点
            method="POST",
            name="qq_group_notify",
            handle_func=handle_qq_notify,
        )
    )
