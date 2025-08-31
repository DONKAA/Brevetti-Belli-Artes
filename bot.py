import discord
from discord.ext import commands
import json
import random

# --- CONFIGURAZIONE BOT ---
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- CARICAMENTO DOMANDE ---
with open("domande.json", "r", encoding="utf-8") as f:
    domande = json.load(f)

# Creiamo una lista unica di domande con indicazione della categoria
tutte_domande = []
for categoria, lista in domande.items():
    for domanda in lista:
        domanda["categoria"] = categoria
        tutte_domande.append(domanda)

# Mischiamo tutte le domande
random.shuffle(tutte_domande)

# Stato dei test degli utenti
utenti_test = {}

# --- FUNZIONE PER INVIARE UNA DOMANDA ---
async def invia_domanda(utente):
    stato = utenti_test[utente.id]
    indice = stato["indice"]

    if indice >= len(tutte_domande):
        # Test completato → calcoliamo il risultato
        punteggi = stato["punteggi"]
        totale = sum(punteggi.values())

        risultato = "**Risultato del test:**\n"
        for cat, score in punteggi.items():
            percentuale = (score / totale * 100) if totale > 0 else 0
            risultato += f"- **{cat.capitalize()}**: {percentuale:.1f}%\n"

        await stato["canale"].send(risultato)
        del utenti_test[utente.id]
        return

    domanda_corrente = tutte_domande[indice]
    testo_domanda = f"**Domanda {indice + 1}/{len(tutte_domande)}** ({domanda_corrente['categoria'].capitalize()})\n"
    testo_domanda += domanda_corrente["domanda"] + "\n"
    for i, opzione in enumerate(domanda_corrente["opzioni"]):
        testo_domanda += f"{i + 1}. {opzione}\n"

    msg = await stato["canale"].send(testo_domanda)

    def check(m):
        return m.author == utente and m.channel == stato["canale"]

while True:
    risposta = await bot.wait_for("message", check=check)
    content = risposta.content.strip()

    if not content.isdigit():
        await stato["canale"].send(f"⚠️ Risposta non valida! Invia un numero tra 1 e {len(domanda_corrente['opzioni'])}.")
        continue  # rimane sulla stessa domanda

    risposta_idx = int(content) - 1
    if risposta_idx < 0 or risposta_idx >= len(domanda_corrente["opzioni"]):
        await stato["canale"].send(f"⚠️ Risposta non valida! Invia un numero tra 1 e {len(domanda_corrente['opzioni'])}.")
        continue  # rimane sulla stessa domanda

    # risposta valida → aggiorna punteggio se corretta
    if risposta_idx == domanda_corrente["corretta"]:
        stato["punteggi"][domanda_corrente["categoria"]] += 1
    break  # esce dal loop e passa alla prossima domanda


# --- COMANDO PER AVVIARE IL TEST ---
@bot.command(name="iniziatest")
async def inizia_test(ctx):
    if ctx.author.id in utenti_test:
        await ctx.send("Hai già un test in corso!")
        return

    utenti_test[ctx.author.id] = {
        "indice": 0,
        "punteggi": {"fanteria": 0, "pilota": 0},
        "canale": ctx.channel
    }

    await ctx.send(f"{ctx.author.mention}, iniziamo il test!")
    await invia_domanda(ctx.author)

# --- AVVIO BOT ---
bot.run("MTQxMTc0MjU4MzQ3Mzk2MzE2MA.GmAbSY.IoQ_XtEIdNLPnMvD6cFo4bvQliiJS-acKPgWl4")
