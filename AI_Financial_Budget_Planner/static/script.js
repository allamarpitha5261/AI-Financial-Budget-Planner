let totalExpense = 0;

let expenses = [];


function addExpense() {

    let income =
        Number(document.getElementById("income").value);


    let category =
        document.getElementById("category").value;


    let expense =
        Number(document.getElementById("expense").value);


    if (income <= 0) {

        alert("Please enter your monthly income.");

        return;
    }


    if (expense <= 0) {

        alert("Please enter a valid expense amount.");

        return;
    }


    // Add expense to total

    totalExpense =
        totalExpense + expense;


    // Save expense in JavaScript

    expenses.push({

        category: category,

        amount: expense

    });


    // Send expense to Flask

    fetch("/add_expense", {

        method: "POST",

        headers: {

            "Content-Type":
                "application/json"

        },

        body: JSON.stringify({

            income: income,

            category: category,

            amount: expense

        })

    });


    // Display expense

    let expenseList =
        document.getElementById("expenseList");


    let listItem =
        document.createElement("li");


    listItem.textContent =
        category + " - ₹" + expense;


    expenseList.appendChild(listItem);


    // Calculate savings

    let savings =
        income - totalExpense;


    // Calculate savings rate

    let savingsRate =
        (savings / income) * 100;


    // Display total

    document.getElementById("totalExpense")
        .textContent =
        "₹" + totalExpense;


    // Display savings

    document.getElementById("savings")
        .textContent =
        "₹" + savings;


    // Display savings rate

    document.getElementById("savingsRate")
        .textContent =
        savingsRate.toFixed(1) + "%";


    // Financial status

    let financialStatus =
        document.getElementById("financialStatus");


    if (savingsRate < 10) {

        financialStatus.textContent =
            "Needs Improvement";

    }

    else if (savingsRate < 20) {

        financialStatus.textContent =
            "Good";

    }

    else {

        financialStatus.textContent =
            "Excellent";

    }


    // Save browser data

    localStorage.setItem(
        "income",
        income
    );

    localStorage.setItem(
        "totalExpense",
        totalExpense
    );

    localStorage.setItem(
        "savings",
        savings
    );

    localStorage.setItem(
        "savingsRate",
        savingsRate.toFixed(1)
    );

    localStorage.setItem(
        "financialStatus",
        financialStatus.textContent
    );

    localStorage.setItem(
        "expenses",
        JSON.stringify(expenses)
    );


    // Clear input

    document.getElementById("expense").value = "";

}