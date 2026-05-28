import json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

path = r"C:\Users\Usuario\Videos\video\reference\metadata\channel_recent.jsonl"
with open(path, 'r', encoding='utf-8') as f:
    videos = [json.loads(l) for l in f if l.strip()]

print(f"Total videos en la pagina: {len(videos)}")
print()
print(f"{'#':>2}  {'Dur':>5}  {'Vistas':>8}  Titulo")
print("-" * 80)
total_dur = 0
for i, v in enumerate(videos, 1):
    dur = v.get('duration') or 0
    total_dur += dur
    mm = int(dur // 60); ss = int(dur % 60)
    views = v.get('view_count') or 0
    title = (v.get('title') or '')[:60]
    print(f"{i:>2}  {mm:>2}:{ss:02d}  {views:>8}  {title}")

print()
print(f"Duracion total muestra: {total_dur//60} min")
avg = total_dur / len(videos) if videos else 0
print(f"Duracion promedio: {int(avg//60)}:{int(avg%60):02d}")
