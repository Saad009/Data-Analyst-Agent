import pandas as pd
import ollama
import json

MODEL = "llama3.2"

def summarize_dataframe(df: pd.DataFrame) -> str:
    summary = {
        "rows": len(df),
        "columns": list(df.columns),
        "numeric_columns": list(df.select_dtypes(include='number').columns),
        "date_range": f"{df['date'].min()} to {df['date'].max()}" if 'date' in df.columns else "N/A",
        "sample_values": {}
    }
    for col in df.select_dtypes(include='object').columns:
        summary["sample_values"][col] = df[col].unique()[:5].tolist()

    stats = df.describe().round(2).to_dict()
    return json.dumps({"summary": summary, "stats": stats}, default=str)

def ask_dataframe(question: str, df: pd.DataFrame) -> dict:
    context = build_context(question, df)
    direct_answer = get_direct_answer(question, df)
    chart_config = suggest_chart(question, df)

    if direct_answer:
        return {"answer": direct_answer, "chart": chart_config}

    prompt = f"""Answer in 2 sentences using ONLY exact names and numbers from the context.

Context:
{context}

Question: {question}
Answer:"""

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"num_ctx": 1024, "temperature": 0.1, "num_predict": 150}
    )

    return {"answer": response["message"]["content"], "chart": chart_config}

def get_direct_answer(question: str, df: pd.DataFrame) -> str:
    q = question.lower()

    if any(w in q for w in ["region", "where", "location"]):
        rev = df.groupby("region")["revenue_eur"].sum().sort_values(ascending=False)
        top = rev.index[0]
        val = rev.iloc[0]
        all_regions = "\n".join([f"  {r}: EUR {v:,.2f}" for r, v in rev.items()])
        return f"The highest revenue region is **{top}** with EUR {val:,.2f}.\n\nAll regions:\n{all_regions}"

    if any(w in q for w in ["rep", "sales rep", "who", "agent", "person"]):
        rev = df.groupby("sales_rep")["revenue_eur"].sum().sort_values(ascending=False)
        top = rev.index[0]
        val = rev.iloc[0]
        all_reps = "\n".join([f"  {r}: EUR {v:,.2f}" for r, v in rev.items()])
        return f"The top sales rep is **{top}** with EUR {val:,.2f}.\n\nAll reps:\n{all_reps}"

    if any(w in q for w in ["margin", "profit", "profitab"]):
        margin = df.groupby("category")["margin_pct"].mean().round(1).sort_values(ascending=False)
        top = margin.index[0]
        val = margin.iloc[0]
        all_margins = "\n".join([f"  {c}: {v}%" for c, v in margin.items()])
        return f"The best margin category is **{top}** at {val}%.\n\nAll categories:\n{all_margins}"

    if any(w in q for w in ["category", "product type"]):
        rev = df.groupby("category")["revenue_eur"].sum().sort_values(ascending=False)
        top = rev.index[0]
        val = rev.iloc[0]
        all_cats = "\n".join([f"  {c}: EUR {v:,.2f}" for c, v in rev.items()])
        return f"The top category is **{top}** with EUR {val:,.2f}.\n\nAll categories:\n{all_cats}"

    if any(w in q for w in ["price", "discount"]):
        disc = df.groupby("category")["discount_pct"].mean().round(2).sort_values(ascending=False)
        all_disc = "\n".join([f"  {c}: {v*100:.1f}%" for c, v in disc.items()])
        return f"Average discounts by category:\n{all_disc}"
    if any(w in q for w in ["trend", "month", "time", "over", "growth"]):
        df["month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
        monthly = df.groupby("month")["revenue_eur"].sum().round(2)
        best_month = monthly.idxmax()
        worst_month = monthly.idxmin()
        all_months = "\n".join([f"  {m}: EUR {v:,.2f}" for m, v in monthly.items()])
        return f"Best month: **{best_month}** with EUR {monthly[best_month]:,.2f}.\nWorst month: **{worst_month}** with EUR {monthly[worst_month]:,.2f}.\n\nAll months:\n{all_months}"

    if any(w in q for w in ["product", "item", "best selling"]):
        rev = df.groupby("product")["revenue_eur"].sum().sort_values(ascending=False)
        top = rev.index[0]
        val = rev.iloc[0]
        all_prods = "\n".join([f"  {p}: EUR {v:,.2f}" for p, v in rev.items()])
        return f"Best selling product: **{top}** with EUR {val:,.2f}.\n\nAll products:\n{all_prods}"

    if any(w in q for w in ["total", "overall", "summary"]):
        total_rev = df["revenue_eur"].sum()
        total_profit = df["profit_eur"].sum()
        avg_margin = df["margin_pct"].mean()
        total_orders = len(df)
        return f"**Summary:**\n  Total Revenue: EUR {total_rev:,.2f}\n  Total Profit: EUR {total_profit:,.2f}\n  Average Margin: {avg_margin:.1f}%\n  Total Transactions: {total_orders}"


    return None


def build_context(question: str, df: pd.DataFrame) -> str:
    q = question.lower()
    context_parts = []

    if any(w in q for w in ["region", "where", "location"]):
        rev_region = df.groupby("region")["revenue_eur"].sum().round(2).sort_values(ascending=False)
        top_region = rev_region.index[0]
        top_value = rev_region.iloc[0]
        context_parts.append(f"Revenue by region:\n{rev_region.to_string()}")
        context_parts.append(f"Highest revenue region: {top_region} with EUR {top_value:,.2f}")

    if any(w in q for w in ["category", "product type", "type"]):
        rev_cat = df.groupby("category")["revenue_eur"].sum().round(2).sort_values(ascending=False)
        context_parts.append(f"Revenue by category:\n{rev_cat.to_string()}")
        context_parts.append(f"Top category: {rev_cat.index[0]} with EUR {rev_cat.iloc[0]:,.2f}")

    if any(w in q for w in ["rep", "sales rep", "person", "who", "agent"]):
        rev_rep = df.groupby("sales_rep")["revenue_eur"].sum().round(2).sort_values(ascending=False)
        top_rep = rev_rep.index[0]
        top_val = rev_rep.iloc[0]
        context_parts.append(f"Revenue by sales rep:\n{rev_rep.to_string()}")
        context_parts.append(f"Top sales rep: {top_rep} with EUR {top_val:,.2f}")

    if any(w in q for w in ["margin", "profit", "profitab"]):
        margin_cat = df.groupby("category")["margin_pct"].mean().round(2).sort_values(ascending=False)
        total_profit = df["profit_eur"].sum()
        context_parts.append(f"Average margin by category:\n{margin_cat.to_string()}")
        context_parts.append(f"Total profit: EUR {total_profit:,.2f}")
        context_parts.append(f"Best margin category: {margin_cat.index[0]} at {margin_cat.iloc[0]}%")

    if any(w in q for w in ["price", "discount", "pricing"]):
        price_cat = df.groupby("category")["unit_price"].mean().round(2).sort_values(ascending=False)
        disc_cat = df.groupby("category")["discount_pct"].mean().round(2).sort_values(ascending=False)
        context_parts.append(f"Average unit price by category:\n{price_cat.to_string()}")
        context_parts.append(f"Average discount by category:\n{disc_cat.to_string()}")

    if any(w in q for w in ["trend", "month", "time", "over", "growth"]):
        df["month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
        monthly = df.groupby("month")["revenue_eur"].sum().round(2)
        best_month = monthly.idxmax()
        context_parts.append(f"Monthly revenue:\n{monthly.to_string()}")
        context_parts.append(f"Best month: {best_month} with EUR {monthly[best_month]:,.2f}")

    if not context_parts:
        total_rev = df["revenue_eur"].sum()
        context_parts.append(f"Total revenue across {len(df)} transactions: EUR {total_rev:,.2f}")

    return "\n\n".join(context_parts)

def suggest_chart(question: str, df: pd.DataFrame) -> dict:
    q = question.lower()

    if any(w in q for w in ["trend", "month", "time", "over", "growth"]):
        df["month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
        data = df.groupby("month")["revenue_eur"].sum().reset_index()
        return {"type": "line", "x": "month", "y": "revenue_eur", "data": data.to_dict("records"), "title": "Monthly Revenue (EUR)"}

    if any(w in q for w in ["region", "where"]):
        data = df.groupby("region")["revenue_eur"].sum().reset_index()

    if any(w in q for w in ["region", "where", "location", "map"]):
        data = df.groupby("region")["revenue_eur"].sum().reset_index()
        return {"type": "map", "x": "region", "y": "revenue_eur", "data": data.to_dict("records"), "title": "Revenue by Region (EUR)"}    