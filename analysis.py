from pathlib import Path
import argparse,json
import pandas as pd,numpy as np,matplotlib.pyplot as plt,seaborn as sns
from scipy import stats
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs"
def run(path=ROOT/"data"/"superstore_analysis_ready.csv"):
    df=pd.read_csv(path,parse_dates=["OrderDate","ShipDate"]).drop_duplicates()
    audit={"rows_after_dedup":len(df),"missing_by_column":df.isna().sum().to_dict()}
    df=df.dropna(subset=["OrderDate","Sales","Profit","Quantity","CustomerID"])
    df=df[df.Quantity>0].copy()
    df["Month"]=df.OrderDate.dt.to_period("M").astype(str)
    df["DiscountBand"]=pd.cut(df.Discount,[-.001,0,.1,.2,.5,1],labels=["0","0-10%","10-20%","20-50%","50%+"])
    orders=df.groupby("OrderID").agg(Sales=("Sales","sum"),Profit=("Profit","sum")).reset_index()
    kpis={"sales":round(df.Sales.sum(),2),"profit":round(df.Profit.sum(),2),"orders":int(df.OrderID.nunique()),
          "customers":int(df.CustomerID.nunique()),"units":int(df.Quantity.sum()),
          "average_order_value":round(orders.Sales.mean(),2),"profit_margin_pct":round(df.Profit.sum()/df.Sales.sum()*100,2)}
    monthly=df.groupby("Month").agg(Sales=("Sales","sum"),Profit=("Profit","sum")).reset_index()
    cat=df.groupby(["Category","SubCategory"]).agg(Sales=("Sales","sum"),Profit=("Profit","sum"),Units=("Quantity","sum")).reset_index().sort_values("Sales",ascending=False)
    region=df.groupby(["Region","State"]).agg(Sales=("Sales","sum"),Profit=("Profit","sum")).reset_index()
    ref=df.OrderDate.max()+pd.Timedelta(days=1)
    rfm=df.groupby(["CustomerID","CustomerName"]).agg(Recency=("OrderDate",lambda x:(ref-x.max()).days),Frequency=("OrderID","nunique"),Monetary=("Sales","sum")).reset_index()
    for c,s in [("Recency","R"),("Frequency","F"),("Monetary","M")]:
        rfm[s]=pd.qcut(rfm[c].rank(method="first"),4,labels=[1,2,3,4]).astype(int)
        if c=="Recency": rfm[s]=5-rfm[s]
    rfm["RFMScore"]=rfm[["R","F","M"]].astype(str).agg("".join,axis=1)
    a=orders.merge(df[["OrderID","Segment"]].drop_duplicates(),on="OrderID")
    x=a.loc[a.Segment=="Consumer","Profit"]; y=a.loc[a.Segment=="Corporate","Profit"]
    t,p=stats.ttest_ind(x,y,equal_var=False)
    OUT.mkdir(exist_ok=True)
    for name,obj in [("cleaned_data.csv",df),("monthly_trends.csv",monthly),("category_subcategory.csv",cat),("region_state.csv",region),("customer_rfm.csv",rfm)]:
        obj.to_csv(OUT/name,index=False)
    summary={"kpis":kpis,"quality_audit":audit,"welch_consumer_vs_corporate_profit":{"t":float(t),"p":float(p)}}
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2))
    sns.set_theme(style="whitegrid")
    charts=[
      ("monthly_sales.png",lambda ax:ax.plot(monthly.Month,monthly.Sales,marker="o"),"Monthly sales"),
      ("category_profit.png",lambda ax:sns.barplot(data=cat.groupby("Category",as_index=False).Profit.sum(),x="Profit",y="Category",color="steelblue",ax=ax),"Profit by category"),
      ("discount_profit.png",lambda ax:sns.scatterplot(data=df.sample(min(2000,len(df)),random_state=1),x="Discount",y="Profit",hue="Category",ax=ax),"Discount vs profit"),
      ("regional_sales.png",lambda ax:sns.barplot(data=region.groupby("Region",as_index=False).Sales.sum(),x="Region",y="Sales",color="steelblue",ax=ax),"Sales by region")]
    for fn,draw,title in charts:
        fig,ax=plt.subplots(figsize=(10,5)); draw(ax); ax.set_title(title); fig.tight_layout(); fig.savefig(OUT/fn,dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,5)); sns.heatmap(df[["Sales","Quantity","Discount","Profit","UnitPrice","ShipDays"]].corr(),annot=True,cmap="vlag",ax=ax); fig.tight_layout(); fig.savefig(OUT/"correlation.png",dpi=150); plt.close(fig)
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--data",default=str(ROOT/"data"/"superstore_analysis_ready.csv")); run(ap.parse_args().data)
