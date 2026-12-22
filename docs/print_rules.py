"""Print the German Markdown game guides with ReportLab."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth

Path("output/pdf").mkdir(parents=True,exist_ok=True)

def build(source, name, cuts, title):
    sections=Path("docs",source+".md").read_text(encoding="utf-8").split("\n## ")[1:]
    doc=Canvas("output/pdf/"+name+".pdf", pagesize=A4)
    doc.setTitle(name)
    for num,(start,end) in enumerate(zip(cuts,cuts[1:]),1):
        doc.setFillColor(HexColor("#121b30"))
        doc.rect(0,719,600,130,fill=1,stroke=0)
        doc.setFillColor(HexColor("#f4cd8a"))
        doc.setFont("Helvetica-Bold",10)
        doc.drawString(46,799,"FUNKENREISE     /     EIN PLANESWALKER-ABENTEUER")
        doc.setFont("Times-Roman",29)
        doc.drawString(46,750,title[num-1])
        y=677
        for sec in sections[start:end]:
            header,*paras=sec.strip().split("\n\n")
            doc.setFont("Helvetica-Bold",14)
            doc.setFillColor(HexColor("#764922"))
            doc.drawString(46,y,header)
            y-=22
            doc.setFont("Helvetica",11.8)
            doc.setFillColor(HexColor("#1a2539"))
            for para in paras:
                for line in simpleSplit(para,"Helvetica",11.8,500):
                    doc.drawString(46,y,line)
                    y-=16
                y-=7
            y-=8
        print(name,num,y)
        assert y>=28
        doc.setStrokeColor(HexColor("#cba776"))
        doc.line(46,55,549,55)
        doc.setFont("Helvetica",10)
        doc.drawString(46,36,"FUNKENREISE")
        doc.drawRightString(548,36,f"{num}    /    {len(cuts)-1}")
        doc.showPage()
    doc.save()

build("kurzregeln","Tischhilfe",[0,5],["In fünf Schritten zum Duell"])
build("spielregeln","Spielregeln",[0,3,5,7],["Die Reise beginnt","Länder und Begegnungen","Vom Deckbau zum Finale"])
