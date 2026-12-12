from datetime import datetime, timezone
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf(df, output_dir="results"):
    if df.empty:
        raise ValueError("No metrics to report")
    folder=Path(output_dir); folder.mkdir(parents=True,exist_ok=True)
    path=folder/("report_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".pdf")
    styles=getSampleStyleSheet()
    data=[["Slice","Mean Mbps","Latency ms","Loss %","SLA ticks %"]]
    for name,g in df.groupby("slice"):
        data.append([name,f"{g.throughput_mbps.mean():.2f}",f"{g.latency_ms.mean():.3f}",
                     f"{g.loss_pct.mean():.2f}",f"{100*g.sla_met.mean():.1f}"])
    table=Table(data,repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#20324a")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),0.5,colors.grey),("PADDING",(0,0),(-1,-1),8)]))
    SimpleDocTemplate(str(path),pagesize=A4).build([Paragraph("5G Network Slicing Simulation",styles["Title"]),Paragraph("Illustrative capacity and queue estimates. Not measurements of a deployed network.",styles["BodyText"]),Spacer(1,18),table])
    return str(path)
