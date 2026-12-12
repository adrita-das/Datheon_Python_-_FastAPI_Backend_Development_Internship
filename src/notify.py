import asyncio
import logging

logger = logging.getLogger("uvicorn.error")


async def notify_new_book(title: str, owner: str) ->None :
    await asyncio.sleep(3)
    logger.info("Notification sent: book '%s' added by %s", title, owner)
    