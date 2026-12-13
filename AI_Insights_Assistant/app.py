


import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="E-commerce Insights Assistant",
    page_icon="📊",
    layout="wide"
)

st.title("E-commerce AI Insights Assistant")
st.write(
    "Ask business questions about returns, refunds and revenue."
)

# Locate cleaned data folder
DATA_PATH = Path(__file__).resolve().parent.parent / "cleaned_data"


# Load datasets
@st.cache_data
def load_data():
    files = {
        "Customers": "customers.csv",
        "Orders": "orders.csv",
        "Order Items": "order_items.csv",
        "Payments": "payments.csv",
        "Products": "products.csv",
        "Returns": "returns.csv"
    }

    data = {}

    for name, filename in files.items():
        data[name] = pd.read_csv(DATA_PATH / filename)

    return data


# Prepare item-level analysis data
def prepare_items(data):

    items = data["Order Items"].copy()
    orders = data["Orders"].copy()
    products = data["Products"].copy()
    returns = data["Returns"].copy()

    items = items.merge(
        orders[
            [
                "order_id",
                "customer_id",
                "order_status",
                "actual_delivery_date",
                "promised_delivery_date"
            ]
        ],
        on="order_id",
        how="left"
    )

    items = items.merge(
        products[["product_id", "product_name", "category"]],
        on="product_id",
        how="left"
    )

    # Include delivered and returned orders
    items = items[
        items["order_status"].isin(["Delivered", "Returned"])
    ].copy()

    # Identify returned items
    returned_ids = set(returns["order_item_id"].dropna())

    items["is_returned"] = items["order_item_id"].isin(returned_ids)

    # Identify delivery status
    actual = pd.to_datetime(
        items["actual_delivery_date"], errors="coerce"
    )

    promised = pd.to_datetime(
        items["promised_delivery_date"], errors="coerce"
    )

    items["delivery_status"] = "Not Delivered"
    delivered = actual.notna()

    items.loc[delivered, "delivery_status"] = "On Time"

    late = delivered & (actual > promised)

    items.loc[late, "delivery_status"] = "Late"

    return items


# Prepare return-level analysis data
def prepare_returns(data):

    returns = data["Returns"].copy()
    items = data["Order Items"].copy()
    orders = data["Orders"].copy()
    customers = data["Customers"].copy()
    products = data["Products"].copy()

    returns = returns.merge(
        items[
            [
                "order_item_id",
                "order_id",
                "product_id",
                "net_item_revenue"
            ]
        ],
        on="order_item_id",
        how="left"
    )

    returns = returns.merge(
        products[["product_id", "category"]],
        on="product_id",
        how="left"
    )

    returns = returns.merge(
        orders[["order_id", "customer_id"]],
        on="order_id",
        how="left"
    )

    returns = returns.merge(
        customers[
            ["customer_id", "city", "customer_segment"]
        ],
        on="customer_id",
        how="left"
    )

    return returns


# Generate answers from actual project data
def answer_question(question, data):

    q = question.lower()

    items = prepare_items(data)
    returns = prepare_returns(data)

    # 1. Return rate by category
    if "return rate" in q and "category" in q:

        result = (
            items.groupby("category")
            .agg(
                Total_Items=("order_item_id", "nunique"),
                Returned_Items=("is_returned", "sum")
            )
            .reset_index()
        )

        result["Return_Rate"] = (
            result["Returned_Items"] /
            result["Total_Items"] * 100
        )

        result = result.sort_values(
            "Return_Rate", ascending=False
        )

        highest = result.iloc[0]

        answer = (
            f"**{highest['category']}** has the highest return rate "
            f"at **{highest['Return_Rate']:.2f}%**."
        )

        return answer, result

    # 2. Highest number of returns by category
    elif "category" in q and (
        "highest returns" in q or "most returns" in q
    ):

        result = (
            items.groupby("category")
            .agg(
                Returned_Items=("is_returned", "sum")
            )
            .reset_index()
            .sort_values("Returned_Items", ascending=False)
        )

        highest = result.iloc[0]

        answer = (
            f"**{highest['category']}** has the highest number "
            f"of returned items: **{int(highest['Returned_Items']):,}**."
        )

        return answer, result

    # 3. Return reasons
    elif "reason" in q or "why" in q:

        result = (
            returns["return_reason"]
            .value_counts()
            .reset_index()
        )

        result.columns = ["Return Reason", "Return Count"]

        highest = result.iloc[0]

        answer = (
            f"The most common return reason is "
            f"**{highest['Return Reason']}**, "
            f"with **{highest['Return Count']:,}** cases."
        )

        return answer, result

    # 4. Pending refunds
    elif "pending" in q and "refund" in q:

        pending = returns[
            returns["return_status"] == "Refund Pending"
        ]

        amount = pending["refund_amount"].sum()
        count = len(pending)

        answer = (
            f"Pending refund amount is **₹{amount:,.2f}** "
            f"across **{count:,} cases**."
        )

        return answer, None

    # 5. Refunded amount
    elif "refunded amount" in q or "total refunded" in q:

        refunded = returns[
            returns["return_status"] == "Refunded"
        ]

        amount = refunded["refund_amount"].sum()

        answer = (
            f"Total successfully refunded amount is "
            f"**₹{amount:,.2f}** across "
            f"**{len(refunded):,} cases**."
        )

        return answer, None

    # 6. Potential excess refund / leakage
    elif "leakage" in q or "excess refund" in q:

        returns["excess_amount"] = (
            returns["refund_amount"] -
            returns["net_item_revenue"]
        ).clip(lower=0)

        result = returns[
            returns["excess_amount"] > 0
        ]

        amount = result["excess_amount"].sum()

        answer = (
            f"Potential excess refund identified: "
            f"**₹{amount:,.2f}** across "
            f"**{len(result):,} candidate cases**. "
            "These are candidates for investigation, "
            "not confirmed financial losses."
        )

        return answer, None

    # 7. Refunds by city
    elif "city" in q and "refund" in q:

        result = (
            returns.groupby("city")
            .agg(
                Refund_Amount=("refund_amount", "sum")
            )
            .reset_index()
            .sort_values("Refund_Amount", ascending=False)
        )

        highest = result.iloc[0]

        answer = (
            f"**{highest['city']}** has the highest refund amount: "
            f"**₹{highest['Refund_Amount']:,.2f}**."
        )

        return answer, result

    # 8. Return rate by customer segment
    elif "segment" in q:

        result = (
            items.groupby("customer_segment")
            .agg(
                Total_Items=("order_item_id", "nunique"),
                Returned_Items=("is_returned", "sum")
            )
            .reset_index()
        )

        result["Return_Rate"] = (
            result["Returned_Items"] /
            result["Total_Items"] * 100
        )

        result = result.sort_values(
            "Return_Rate", ascending=False
        )

        highest = result.iloc[0]

        answer = (
            f"**{highest['customer_segment']}** has the highest "
            f"return rate at **{highest['Return_Rate']:.2f}%**."
        )

        return answer, result

    # 9. Delivery status and returns
    elif "delivery" in q or "late" in q:

        result = (
            items.groupby("delivery_status")
            .agg(
                Total_Items=("order_item_id", "nunique"),
                Returned_Items=("is_returned", "sum")
            )
            .reset_index()
        )

        result["Return_Rate"] = (
            result["Returned_Items"] /
            result["Total_Items"] * 100
        )

        result = result.sort_values(
            "Return_Rate", ascending=False
        )

        answer = (
            "Here is the return rate across delivery statuses. "
            "This shows an association, not proof of causation."
        )

        return answer, result

    # 10. Revenue by category
    elif "revenue" in q and "category" in q:

        result = (
            items.groupby("category")["net_item_revenue"]
            .sum()
            .reset_index()
            .sort_values("net_item_revenue", ascending=False)
        )

        result.columns = ["Category", "Net Revenue"]

        highest = result.iloc[0]

        answer = (
            f"**{highest['Category']}** generates the highest "
            f"net revenue: **₹{highest['Net Revenue']:,.2f}**."
        )

        return answer, result

    # 11. Total returns
    elif "total returns" in q or "return count" in q:

        count = returns["return_id"].nunique()

        answer = f"Total recorded returns: **{count:,}**."

        return answer, None

    # 12. Total refund amount
    elif "total refund" in q or "refund amount" in q:

        amount = returns["refund_amount"].sum()

        answer = (
            f"Total refund amount across all return records is "
            f"**₹{amount:,.2f}**."
        )

        return answer, None

    else:

        answer = (
            "I could not identify that question yet. "
            "Try asking about return rates, categories, "
            "refunds, return reasons, cities, customer segments "
            "or delivery performance."
        )

        return answer, None


# Main application
try:

    data = load_data()

    st.success("All 6 project datasets loaded successfully!")

    st.subheader("Dataset Overview")

    cols = st.columns(3)

    for i, (name, df) in enumerate(data.items()):

        with cols[i % 3]:
            st.metric(name, f"{len(df):,} rows")

    selected_dataset = st.selectbox(
        "Explore a dataset",
        list(data.keys())
    )

    st.subheader(selected_dataset)

    st.dataframe(
        data[selected_dataset].head(10),
        use_container_width=True
    )

    st.subheader("Dataset Columns")

    st.write(data[selected_dataset].columns.tolist())

    st.divider()

    st.subheader("Ask Your Business Question")
    st.caption("Try one of these business questions:")

    suggested_questions = [
        "Which category has the highest return rate?",
        "What are the major reasons for returns?",
        "How much refund amount is still pending?",
        "Which city has the highest refunds?",
        "Which customer segment has the highest return rate?"
    ]

    selected_question = st.selectbox(
        "Suggested Questions",
        ["Choose a question"] + suggested_questions
    )

    user_question = st.text_input(
        "Enter your question:",
        placeholder="Which category has the highest return rate?"
    )

    if st.button("Analyze"):

        if user_question.strip():

            answer, result = answer_question(
                user_question, data
            )

            st.subheader("Analysis Result")

            st.markdown(answer)

            if result is not None:

                st.dataframe(
                    result,
                    use_container_width=True
                )

        else:

            st.warning("Please enter a question first.")

except Exception as e:

    st.error(f"Unable to process the application: {e}")
