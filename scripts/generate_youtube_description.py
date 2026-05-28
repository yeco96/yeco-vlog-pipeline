"""Genera el bloque listo-para-pegar de YouTube description con capitulos y atribuciones."""
import json
from pathlib import Path
WORK = Path(r"C:\Users\Usuario\Videos\video\work")
t = json.loads((WORK/"timeline_v3.json").read_text(encoding='utf-8'))

description = []
description.append("De Los Santos a Quepos en moto — 300 kilómetros cruzando la cordillera de Costa Rica,")
description.append("una caída, una señora que nos invita a desayunar, y la llegada al Pacífico.")
description.append("")
description.append("Dos amigos. Dos motos (Honda CRF250L y CRF230). Dos días. Pura vida.")
description.append("")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("📌 CAPÍTULOS")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
for ch in t["chapters"]:
    m = int(ch["start"]//60); s = int(ch["start"]%60)
    description.append(f"{m:>2}:{s:02d}  {ch['title']}")
description.append("")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("🏍️ EQUIPO")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("• Moto 1: Honda CRF250L")
description.append("• Moto 2: Honda CRF230")
description.append("• Cámara: GoPro Hero (1080p30 / chin mount)")
description.append("")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("🗺️ RUTA")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("Los Santos (Tarrazú) → San Gabriel → Mercedes Sur → Zapatón → ")
description.append("Puriscal (Centro) → Chires → Parrita → Bejuco → Quepos / Manuel Antonio → ")
description.append("Camping → Regreso a Tarrazú")
description.append("")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("🎵 MÚSICA")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("Tracks royalty-free de Pixabay Music:")
for m in t["music_tracks"]:
    if m not in description[-3:]:  # evitar duplicados
        description.append(f"• {m.replace('.mp3','').replace('_',' ')}")
description.append("Licencia: Pixabay Content License (uso comercial permitido)")
description.append("")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("👍 SI TE GUSTÓ:")
description.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
description.append("Suscríbete al canal y déjame saber cuál sería el próximo viaje.")
description.append("")
description.append("#motoaventura #costarica #offroad #overland #motorcycle #vlogviaje #motocros")
description.append("#hondacrf #puravida #losangeles #puriscal #quepos #manuelantonio #adventure")
description.append("#motorcycletravel #adventureriding #motovlog #costaricaadventure")

out = WORK / "youtube_description.txt"
out.write_text("\n".join(description), encoding='utf-8')
import shutil
shutil.copy(out, r"C:\Users\Usuario\Videos\video\output\youtube_description.txt")
print(f"Description: {len(description)} lineas")
print(f"Guardado: {out}")
