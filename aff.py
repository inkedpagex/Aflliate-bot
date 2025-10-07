from telethon import TelegramClient, events
import asyncio
import logging

# Setup logging
logging.basicConfig(
    format='[%(levelname)s/%(asctime)s] %(name)s: %(message)s',
    level=logging.INFO
)

# ===== YOUR BOT CREDENTIALS =====
API_ID = 22205560
API_HASH = '43262facf7ed8f658d9f797efa2528d3'
PHONE = '+918076538428'
BOT_TOKEN = '8494394108:AAH5LMMlrW-GSG9Jd1wrTkNyLN1cE_9nbw0'  # Get from @BotFather

# ExtraPe Bot
EXTRAPE_BOT = '@ExtraPeBot'
# ================================

# Create two clients: one for your bot, one for ExtraPe interaction
bot_client = TelegramClient('your_bot_session', API_ID, API_HASH)
extrape_client = TelegramClient('extrape_interaction', API_ID, API_HASH)


async def get_affiliate_link(product_url):
    """
    Send product URL to ExtraPe bot and get affiliate link
    """
    try:
        # Send product link to ExtraPe
        await extrape_client.send_message(EXTRAPE_BOT, product_url)
        
        # Wait for response
        await asyncio.sleep(4)
        
        # Get the latest reply from ExtraPe bot
        async for msg in extrape_client.iter_messages(EXTRAPE_BOT, limit=5):
            # Skip our own sent message
            if msg.out:
                continue
            
            # Return first bot reply
            if msg.text:
                return msg.text
            
            # If message has buttons/links
            if msg.buttons:
                button_text = "\n".join([
                    " | ".join([btn.text for btn in row])
                    for row in msg.buttons
                ])
                return f"{msg.text}\n\n🔘 Buttons:\n{button_text}"
        
        return "⚠️ No response received from ExtraPe bot. Please try again."
    
    except Exception as e:
        logging.error(f"Error getting affiliate link: {e}")
        return f"❌ Error: {str(e)}"


@bot_client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    """Welcome message"""
    welcome_msg = """
🎉 **Welcome to Affiliate Link Generator!**

📦 **How to use:**
1. Send me any e-commerce product link
2. I'll fetch the affiliate link from ExtraPe
3. You get your affiliate link instantly!

🛍️ **Supported Platforms:**
• Amazon
• Flipkart
• Myntra
• Meesho
• And many more!

💡 **Just send any product link to get started!**
    """
    await event.respond(welcome_msg)


@bot_client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    """Help message"""
    help_msg = """
❓ **Help & Commands**

📤 **Usage:**
Just send me any product link from:
• Amazon
• Flipkart
• Myntra
• Meesho
• Other e-commerce sites

🤖 **Commands:**
/start - Start the bot
/help - Show this help message
/about - About this bot

⚡ **Example:**
Send: `https://amzn.in/d/abc123`
Get: Affiliate link with commission details!
    """
    await event.respond(help_msg)


@bot_client.on(events.NewMessage(pattern='/about'))
async def about_handler(event):
    """About message"""
    about_msg = """
ℹ️ **About This Bot**

This bot automatically generates affiliate links using ExtraPe Bot.

🔗 Powered by: @ExtraPeBot
⚙️ Built with: Telethon
💰 Earn commissions on every sale!

📧 For support: [Your Contact]
    """
    await event.respond(about_msg)


@bot_client.on(events.NewMessage)
async def message_handler(event):
    """Handle product links"""
    
    # Ignore commands (already handled above)
    if event.text.startswith('/'):
        return
    
    user_message = event.text.strip()
    
    # Check if message looks like a URL
    if not ('http://' in user_message or 'https://' in user_message or 'amzn.in' in user_message):
        await event.respond(
            "⚠️ Please send a valid product link.\n\n"
            "Example: https://amzn.in/d/abc123\n\n"
            "Use /help for more information."
        )
        return
    
    # Show processing message
    processing_msg = await event.respond("⏳ Processing your link... Please wait!")
    
    try:
        # Get affiliate link from ExtraPe
        affiliate_response = await get_affiliate_link(user_message)
        
        # Send result to user
        await processing_msg.edit(
            f"✅ **Affiliate Link Generated!**\n\n"
            f"{affiliate_response}\n\n"
            f"💰 Happy earning!"
        )
        
    except Exception as e:
        logging.error(f"Error processing link: {e}")
        await processing_msg.edit(
            f"❌ An error occurred while processing your link.\n\n"
            f"Error: {str(e)}\n\n"
            f"Please try again or contact support."
        )


async def main():
    """Main function to run the bot"""
    
    print("="*60)
    print("🤖 Starting Affiliate Link Bot...")
    print("="*60)
    
    # Start both clients
    await bot_client.start(bot_token=BOT_TOKEN)
    await extrape_client.start(PHONE)
    
    print("✅ Bot started successfully!")
    print(f"📱 Your bot: @{(await bot_client.get_me()).username}")
    print("="*60)
    print("🔄 Bot is running... Press Ctrl+C to stop")
    print("="*60)
    
    # Keep the bot running
    await bot_client.run_until_disconnected()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Bot stopped by user.")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")