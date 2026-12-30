"""Actual offline analysis of the provided workbook (NOT Tableau screenshots)."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
ROOT=Path(__file__).resolve().parents[1]
with (ROOT/'data'/'tableau_sales.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
green='#295a44'; gold='#d1a42c'; light='#f8f9f4'; dark='#153427'
def aggregate(key,measure='Sales'):
    s=defaultdict(Decimal)
    for r in rows:s[r[key]]+=Decimal(r[measure])
    return s
def money(x,pos=None):return f'{x/1e6:,.2f}m' if x>=1e6 else (f'{x/1e3:,.0f}k' if x>=1000 else f'{x:,.0f}')
def style(ax,title):
    ax.set_facecolor('white');ax.set_title(title,loc='left',weight='bold',color=dark,pad=12)
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(length=0,labelsize=10,colors=dark)
    ax.grid(axis='x',alpha=.14);ax.set_axisbelow(True)
def bars(ax,group,title,n=None,measure='Sales'):
    vals=sorted(aggregate(group,measure).items(),key=lambda x:x[1],reverse=True)[:n]
    vals=vals[::-1];ax.barh([x[0] for x in vals],[float(x[1]) for x in vals],color=green,height=.66)
    style(ax,title);ax.xaxis.set_major_formatter(FuncFormatter(money))
    mx=max(float(x[1]) for x in vals);ax.set_xlim(0,mx*1.25)
    for i,(_,v) in enumerate(vals):ax.text(float(v)+mx*.018,i,(f'{float(v):,.2f}' if mx<10000 else money(float(v))),va='center',fontsize=9,color=dark)
def trend(ax):
    vals=sorted(aggregate('OrderYear').items())
    ax.plot([x[0] for x in vals],[float(x[1]) for x in vals],marker='o',color=green,linewidth=2.6)
    style(ax,'Sales trend by order year');ax.yaxis.set_major_formatter(FuncFormatter(money));ax.grid(axis='y',alpha=.15);ax.grid(axis='x',alpha=0)
    ax.text(.02,.04,'2019 and 2023 are partial years',transform=ax.transAxes,fontsize=9,color='#567264')
fig,axs=plt.subplots(2,2,figsize=(15,10),facecolor=light,gridspec_kw={'width_ratios':[1.25,1]})
fig.text(.055,.955,'LITTLE LEMON  /  SALES ANALYSIS',fontsize=23,fontweight='bold',color=dark)
fig.text(.055,.911,'4,631,847.03 source sales  |  1,000 distinct orders  |  21,000 source records',fontsize=14,color=green)
bars(axs[0,0],'CustomerName','Top 10 customers',10)
bars(axs[0,1],'CuisineName','Sales by cuisine')
trend(axs[1,0])
bars(axs[1,1],'CuisineName','Gross margin proxy by cuisine',measure='GrossMarginProxy')
fig.text(.055,.025,'Source: supplied Orders workbook. Sales and gross margin proxy at source-row grain; margins = Sales − Cost. Currency unspecified. Not a Tableau screenshot.',fontsize=10,color='#567264')
fig.subplots_adjust(left=.16,right=.96,top=.865,bottom=.085,wspace=.38,hspace=.35)
fig.savefig(ROOT/'tableau'/'Little_Lemon_Analysis_Preview.png',dpi=160);plt.close(fig)
for filename,func in [
 ('01_customer_sales.png',lambda a:bars(a,'CustomerName','Top 10 customers',10)),
 ('02_cuisine_sales.png',lambda a:bars(a,'CuisineName','Sales by cuisine')),
 ('03_sales_trend.png',trend),
 ('04_profit_proxy.png',lambda a:bars(a,'CuisineName','Gross margin proxy by cuisine',measure='GrossMarginProxy')),
 ('05_course_sales.png',lambda a:bars(a,'CourseName','Sales by course'))]:
    fig,ax=plt.subplots(figsize=(10,5.5),facecolor=light);func(ax);fig.subplots_adjust(left=.27,right=.94,top=.88,bottom=.13)
    fig.text(.04,.025,'Source: supplied workbook | Offline analysis preview (not Tableau)',fontsize=9,color='#567264')
    fig.savefig(ROOT/'tableau'/filename,dpi=150);plt.close(fig)
print('Rendered actual-data chart previews.')
