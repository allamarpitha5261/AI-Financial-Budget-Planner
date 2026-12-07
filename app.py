
from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import os

app = Flask(__name__, template_folder=".", static_folder="assets")

# ==========================================
# DATABASE
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "budget.db"))


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def init_db():

    conn = get_db_connection()

    # EXPENSES
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            income REAL,
            category TEXT,
            amount REAL
        )
    """)

    # BUDGET
    conn.execute("""
        CREATE TABLE IF NOT EXISTS budget_limit (
            id INTEGER PRIMARY KEY,
            amount REAL
        )
    """)

    # INCOME
    conn.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY,
            amount REAL
        )
    """)

    # SAVINGS GOAL
    conn.execute("""
        CREATE TABLE IF NOT EXISTS savings_goal (
            id INTEGER PRIMARY KEY,
            amount REAL
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():

    return redirect(url_for("dashboard"))


# ==========================================
# BUDGET PAGE
# ==========================================

@app.route("/budget")
def budget():

    return render_template("budget.html")


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    return render_template("dashboard.html")


# ==========================================
# SET INCOME
# ==========================================

@app.route("/set_income", methods=["POST"])
def set_income():

    data = request.get_json()

    try:

        amount = float(data["amount"])

    except (KeyError, TypeError, ValueError):

        return jsonify({
            "message": "Invalid income."
        }), 400

    if amount <= 0:

        return jsonify({
            "message": "Income must be greater than 0."
        }), 400

    conn = get_db_connection()

    conn.execute("""
        INSERT OR REPLACE INTO income
        (id, amount)
        VALUES (1, ?)
    """, (amount,))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Income saved successfully."
    })


# ==========================================
# GET INCOME
# ==========================================

@app.route("/get_income")
def get_income():

    conn = get_db_connection()

    income = conn.execute("""
        SELECT amount
        FROM income
        WHERE id = 1
    """).fetchone()

    conn.close()

    if income:

        amount = income["amount"] or 0

    else:

        amount = 0

    return jsonify({
        "income": amount
    })


# ==========================================
# ADD EXPENSE
# ==========================================

@app.route("/add_expense", methods=["POST"])
def add_expense():

    data = request.get_json()

    try:

        income = float(data["income"])

        category = data["category"].strip()

        amount = float(data["amount"])

    except (KeyError, TypeError, ValueError):

        return jsonify({
            "message": "Invalid expense data."
        }), 400

    if income <= 0:

        return jsonify({
            "message": "Income must be greater than 0."
        }), 400

    if not category:

        return jsonify({
            "message": "Please enter a category."
        }), 400

    if amount <= 0:

        return jsonify({
            "message": "Expense amount must be greater than 0."
        }), 400

    conn = get_db_connection()

    # Save income as the latest income
    conn.execute("""
        INSERT OR REPLACE INTO income
        (id, amount)
        VALUES (1, ?)
    """, (income,))

    # Save expense
    conn.execute("""
        INSERT INTO expenses
        (income, category, amount)
        VALUES (?, ?, ?)
    """, (
        income,
        category,
        amount
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Expense saved successfully."
    })


# ==========================================
# GET EXPENSES
# ==========================================

@app.route("/get_expenses")
def get_expenses():

    conn = get_db_connection()

    expenses = conn.execute("""
        SELECT
            id,
            income,
            category,
            amount
        FROM expenses
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    result = []

    for expense in expenses:

        result.append({

            "id": expense["id"],

            "income": expense["income"],

            "category": expense["category"],

            "amount": expense["amount"]

        })

    return jsonify(result)


# ==========================================
# GET SUMMARY
# ==========================================

@app.route("/get_summary")
def get_summary():

    conn = get_db_connection()

    income_data = conn.execute("""
        SELECT amount
        FROM income
        WHERE id = 1
    """).fetchone()

    expense_data = conn.execute("""
        SELECT
            SUM(amount) AS total
        FROM expenses
    """).fetchone()

    conn.close()

    if income_data:

        income = income_data["amount"] or 0

    else:

        income = 0

    expenses = expense_data["total"] or 0

    savings = income - expenses

    if income > 0:

        savings_rate = (
            savings / income
        ) * 100

    else:

        savings_rate = 0

    if income == 0:

        status = "No data available"

    elif savings_rate < 10:

        status = "Needs Improvement"

    elif savings_rate < 20:

        status = "Good"

    else:

        status = "Excellent"

    return jsonify({

        "income": round(income, 2),

        "expenses": round(expenses, 2),

        "savings": round(savings, 2),

        "savings_rate": round(savings_rate, 1),

        "status": status

    })


# ==========================================
# AI FINANCIAL ADVICE
# ==========================================

@app.route("/get_advice")
def get_advice():

    conn = get_db_connection()

    income_data = conn.execute("""
        SELECT amount
        FROM income
        WHERE id = 1
    """).fetchone()

    expense_data = conn.execute("""
        SELECT
            SUM(amount) AS total
        FROM expenses
    """).fetchone()

    budget_data = conn.execute("""
        SELECT amount
        FROM budget_limit
        WHERE id = 1
    """).fetchone()

    categories = conn.execute("""
        SELECT
            category,
            SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    conn.close()

    income = 0

    if income_data:

        income = income_data["amount"] or 0

    expenses = 0

    if expense_data:

        expenses = expense_data["total"] or 0

    budget = 0

    if budget_data:

        budget = budget_data["amount"] or 0

    savings = income - expenses

    if income > 0:

        savings_rate = (
            savings / income
        ) * 100

    else:

        savings_rate = 0

    if income == 0:

        advice = (
            "💡 Please enter your income "
            "and expenses to receive "
            "personalized financial advice."
        )

    elif budget > 0 and expenses > budget:

        advice = (
            "🔴 You have exceeded your "
            "monthly budget. Try reducing "
            "non-essential expenses and "
            "avoid unnecessary purchases."
        )

    elif budget > 0 and expenses >= budget * 0.8:

        advice = (
            "🟡 You have used more than "
            "80% of your monthly budget. "
            "Be careful with your remaining "
            "spending this month."
        )

    elif savings_rate >= 30:

        advice = (
            "🎉 Excellent financial management! "
            "You are saving more than 30% of "
            "your income. Keep maintaining "
            "this good habit."
        )

    elif savings_rate >= 20:

        advice = (
            "👍 Good financial management! "
            "You are saving a healthy portion "
            "of your income. Try to increase "
            "your savings gradually."
        )

    elif savings_rate >= 10:

        advice = (
            "💡 Your finances are manageable, "
            "but try to increase your savings "
            "towards 20% of your income."
        )

    else:

        advice = (
            "⚠️ Your expenses are high compared "
            "with your income. Consider reducing "
            "unnecessary spending and focus on "
            "essential expenses."
        )

    if categories:

        biggest_category = categories[0]["category"]

        biggest_amount = categories[0]["total"]

        advice += (
            " Your highest spending category "
            "is "
            + biggest_category
            + " at ₹"
            + str(round(biggest_amount, 2))
            + "."
        )

    return jsonify({
        "advice": advice
    })


# ==========================================
# SET BUDGET
# ==========================================

@app.route("/set_budget", methods=["POST"])
def set_budget():

    data = request.get_json()

    try:

        amount = float(data["amount"])

    except (KeyError, TypeError, ValueError):

        return jsonify({
            "message": "Invalid budget."
        }), 400

    if amount <= 0:

        return jsonify({
            "message": "Budget must be greater than 0."
        }), 400

    conn = get_db_connection()

    conn.execute("""
        INSERT OR REPLACE INTO budget_limit
        (id, amount)
        VALUES (1, ?)
    """, (amount,))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Budget saved successfully."
    })


# ==========================================
# GET BUDGET
# ==========================================

@app.route("/get_budget")
def get_budget():

    conn = get_db_connection()

    budget = conn.execute("""
        SELECT amount
        FROM budget_limit
        WHERE id = 1
    """).fetchone()

    conn.close()

    if budget:

        amount = budget["amount"] or 0

    else:

        amount = 0

    return jsonify({
        "budget": amount
    })


# ==========================================
# GET BUDGET STATUS
# ==========================================

@app.route("/get_budget_status")
def get_budget_status():

    conn = get_db_connection()

    budget_data = conn.execute("""
        SELECT amount
        FROM budget_limit
        WHERE id = 1
    """).fetchone()

    expense_data = conn.execute("""
        SELECT
            SUM(amount) AS total
        FROM expenses
    """).fetchone()

    conn.close()

    if budget_data:

        budget = budget_data["amount"] or 0

    else:

        budget = 0

    expenses = expense_data["total"] or 0

    remaining = budget - expenses

    if budget == 0:

        status = "No budget set"

    elif expenses > budget:

        status = "Budget Exceeded"

    elif expenses >= budget * 0.8:

        status = "Almost at Budget"

    else:

        status = "Within Budget"

    return jsonify({

        "budget": round(budget, 2),

        "used": round(expenses, 2),

        "remaining": round(remaining, 2),

        "status": status

    })


# ==========================================
# SET SAVINGS GOAL
# ==========================================

@app.route("/set_savings_goal", methods=["POST"])
def set_savings_goal():

    data = request.get_json()

    try:

        amount = float(data["amount"])

    except (KeyError, TypeError, ValueError):

        return jsonify({
            "message": "Invalid savings goal."
        }), 400

    if amount <= 0:

        return jsonify({
            "message": "Savings goal must be greater than 0."
        }), 400

    conn = get_db_connection()

    conn.execute("""
        INSERT OR REPLACE INTO savings_goal
        (id, amount)
        VALUES (1, ?)
    """, (amount,))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Savings goal saved successfully."
    })


# ==========================================
# GET SAVINGS GOAL
# ==========================================

@app.route("/get_savings_goal")
def get_savings_goal():

    conn = get_db_connection()

    goal = conn.execute("""
        SELECT amount
        FROM savings_goal
        WHERE id = 1
    """).fetchone()

    conn.close()

    if goal:

        amount = goal["amount"] or 0

    else:

        amount = 0

    return jsonify({
        "goal": amount
    })


# ==========================================
# CATEGORY ANALYSIS
# ==========================================

@app.route("/get_category_analysis")
def get_category_analysis():

    conn = get_db_connection()

    categories = conn.execute("""
        SELECT
            category,
            SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    total_data = conn.execute("""
        SELECT
            SUM(amount) AS total
        FROM expenses
    """).fetchone()

    conn.close()

    total_expenses = total_data["total"] or 0

    result = []

    for item in categories:

        amount = item["total"] or 0

        if total_expenses > 0:

            percentage = (
                amount / total_expenses
            ) * 100

        else:

            percentage = 0

        result.append({

            "category": item["category"],

            "amount": round(amount, 2),

            "percentage": round(percentage, 1)

        })

    return jsonify({

        "categories": result,

        "total_expenses": round(
            total_expenses,
            2
        )

    })


# ==========================================
# SPENDING ALERT
# ==========================================

@app.route("/get_spending_alert")
def get_spending_alert():

    conn = get_db_connection()

    categories = conn.execute("""
        SELECT
            category,
            SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    total_data = conn.execute("""
        SELECT
            SUM(amount) AS total
        FROM expenses
    """).fetchone()

    conn.close()

    total_expenses = total_data["total"] or 0

    if not categories:

        return jsonify({
            "alert": "💡 No expenses available yet."
        })

    highest_category = categories[0]["category"]

    highest_amount = categories[0]["total"] or 0

    if total_expenses > 0:

        percentage = (
            highest_amount /
            total_expenses
        ) * 100

    else:

        percentage = 0

    if percentage >= 40:

        alert = (
            "⚠️ Spending Alert: "
            + highest_category
            + " is your highest spending "
            "category at ₹"
            + str(round(highest_amount, 2))
            + ", which is "
            + str(round(percentage, 1))
            + "% of your total expenses. "
            "Consider reducing spending "
            "in this category."
        )

    elif percentage >= 25:

        alert = (
            "🟡 Spending Alert: "
            + highest_category
            + " is your highest spending "
            "category at ₹"
            + str(round(highest_amount, 2))
            + ", which is "
            + str(round(percentage, 1))
            + "% of your total expenses. "
            "Keep an eye on this category."
        )

    else:

        alert = (
            "🟢 Your spending is reasonably "
            "distributed across categories."
        )

    return jsonify({
        "alert": alert
    })


# ==========================================
# EDIT EXPENSE
# ==========================================

@app.route(
    "/edit_expense/<int:expense_id>",
    methods=["PUT"]
)
def edit_expense(expense_id):

    data = request.get_json()

    try:

        category = data["category"].strip()

        amount = float(data["amount"])

    except (KeyError, TypeError, ValueError):

        return jsonify({
            "message": "Invalid expense data."
        }), 400

    if not category or amount <= 0:

        return jsonify({
            "message":
            "Please enter valid expense details."
        }), 400

    conn = get_db_connection()

    existing = conn.execute("""
        SELECT id
        FROM expenses
        WHERE id = ?
    """, (expense_id,)).fetchone()

    if not existing:

        conn.close()

        return jsonify({
            "message": "Expense not found."
        }), 404

    conn.execute("""
        UPDATE expenses
        SET category = ?,
            amount = ?
        WHERE id = ?
    """, (
        category,
        amount,
        expense_id
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "message":
        "Expense updated successfully."
    })


# ==========================================
# DELETE EXPENSE
# ==========================================

@app.route(
    "/delete_expense/<int:expense_id>",
    methods=["DELETE"]
)
def delete_expense(expense_id):

    conn = get_db_connection()

    existing = conn.execute("""
        SELECT id
        FROM expenses
        WHERE id = ?
    """, (expense_id,)).fetchone()

    if not existing:

        conn.close()

        return jsonify({
            "message":
            "Expense not found."
        }), 404

    conn.execute("""
        DELETE FROM expenses
        WHERE id = ?
    """, (expense_id,))

    conn.commit()
    conn.close()

    return jsonify({
        "message":
        "Expense deleted successfully."
    })


# ==========================================
# FINANCIAL HEALTH SCORE
# ==========================================

@app.route("/get_financial_health")
def get_financial_health():

    conn = get_db_connection()

    income_data = conn.execute("""
        SELECT amount
        FROM income
        WHERE id = 1
    """).fetchone()

    expense_data = conn.execute("""
        SELECT
            SUM(amount) AS total
        FROM expenses
    """).fetchone()

    budget_data = conn.execute("""
        SELECT amount
        FROM budget_limit
        WHERE id = 1
    """).fetchone()

    conn.close()

    income = 0

    if income_data:

        income = income_data["amount"] or 0

    expenses = 0

    if expense_data:

        expenses = expense_data["total"] or 0

    budget = 0

    if budget_data:

        budget = budget_data["amount"] or 0

    if income <= 0:

        return jsonify({

            "score": 0,

            "status": "No Data",

            "advice":
            "💡 Enter your income and expenses "
            "to calculate your financial health score."

        })

    savings = income - expenses

    savings_rate = (
        savings / income
    ) * 100

    if savings_rate >= 30:

        savings_score = 40

    elif savings_rate >= 20:

        savings_score = 32

    elif savings_rate >= 10:

        savings_score = 22

    elif savings_rate >= 0:

        savings_score = 10

    else:

        savings_score = 0

    if budget > 0:

        budget_usage = (
            expenses / budget
        ) * 100

        if budget_usage <= 70:

            budget_score = 30

        elif budget_usage <= 80:

            budget_score = 25

        elif budget_usage <= 100:

            budget_score = 15

        else:

            budget_score = 0

    else:

        budget_score = 15

    expense_rate = (
        expenses / income
    ) * 100

    if expense_rate <= 60:

        expense_score = 30

    elif expense_rate <= 70:

        expense_score = 25

    elif expense_rate <= 80:

        expense_score = 20

    elif expense_rate <= 90:

        expense_score = 10

    else:

        expense_score = 0

    score = (
        savings_score
        + budget_score
        + expense_score
    )

    if score > 100:

        score = 100

    if score >= 80:

        status = "Excellent"

        advice = (
            "🎉 Excellent! Your financial "
            "habits are healthy. Keep "
            "maintaining your savings and "
            "responsible spending."
        )

    elif score >= 60:

        status = "Good"

        advice = (
            "👍 Good financial health. "
            "Try to increase your savings "
            "and keep your expenses within "
            "your budget."
        )

    elif score >= 40:

        status = "Needs Improvement"

        advice = (
            "💡 Your financial health can "
            "be improved. Focus on reducing "
            "unnecessary expenses and "
            "increasing your savings."
        )

    else:

        status = "Poor"

        advice = (
            "⚠️ Your expenses are high "
            "compared with your income. "
            "Create a spending plan and "
            "focus on essential expenses."
        )

    return jsonify({

        "score": round(score),

        "status": status,

        "advice": advice

    })


# ==========================================
# RESET FINANCIAL DATA
# ==========================================

@app.route(
    "/reset_data",
    methods=["POST"]
)
def reset_data():

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM expenses
    """)

    conn.execute("""
        DELETE FROM budget_limit
    """)

    conn.execute("""
        DELETE FROM savings_goal
    """)

    conn.execute("""
        DELETE FROM income
    """)

    conn.commit()
    conn.close()

    return jsonify({

        "message":
        "All financial data has been reset successfully."

    })


# ==========================================
# START FLASK
# ==========================================

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)





