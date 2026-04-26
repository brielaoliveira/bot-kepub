import os
import subprocess
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

# 🔑 COLOQUE SEU TOKEN AQUI
TOKEN = "8638311669:AAHAxuJdwjEXLFJwbTnAfGyD4O4FQ83DtnQ"

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.document:
        return

    file = update.message.document

    if not file.file_name.endswith(".epub"):
        await update.message.reply_text("Envie um arquivo EPUB.")
        return

    await update.message.reply_text("Convertendo... 📚")

    try:
        # baixar arquivo com nome fixo
        new_file = await file.get_file()
        epub_path = "livro.epub"
        await new_file.download_to_drive(epub_path)

        print("Arquivo recebido")

        # caminho completo do kepubify (IMPORTANTE)
        subprocess.run(
            [r"C:\Users\olive\Downloads\bot-kepub\kepubify.exe", epub_path],
            capture_output=True,
            text=True
        )

        print("Conversão executada")

        # procurar arquivo convertido automaticamente
        kepub_path = None
        for file_name in os.listdir():
            if file_name.endswith(".kepub.epub"):
                kepub_path = file_name
                break

        if kepub_path:
            print("Conversão OK, enviando...")
            with open(kepub_path, "rb") as f:
                await update.message.reply_document(
                    document=f,
                    filename=kepub_path
                )
        else:
            print("Erro: arquivo não encontrado após conversão")
            await update.message.reply_text("Erro na conversão 😢")

    except Exception as e:
        print(f"Erro: {e}")
        await update.message.reply_text(f"Erro: {e}")

    finally:
        # limpar arquivos EPUB gerados
        for file_name in os.listdir():
            if file_name.endswith(".epub"):
                try:
                    os.remove(file_name)
                except:
                    pass

# iniciar bot
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.Document.ALL, handle_file))

print("Bot rodando... 🚀")
app.run_polling()

