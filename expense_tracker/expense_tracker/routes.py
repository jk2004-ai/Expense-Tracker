from flask import Blueprint, render_template, request, redirect, url_for
from datetime import datetime

main = Blueprint('main', __name__)

@main.route('/', methods=['GET', 'POST'])
def index():
    # import inside function to avoid circular-import issues
    from extensions import db
    from models import Expense

    # --- Add new expense ---
    if request.method == 'POST':
        amount = float(request.form['amount'])
        category = request.form['category']
        description = request.form.get('description', '')
        new_expense = Expense(amount=amount, category=category, description=description)
        db.session.add(new_expense)
        db.session.commit()
        return redirect(url_for('main.index'))

    # --- Filtering / Search logic ---
    search_category = request.args.get('search_category', '').strip()
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')

    expenses_query = Expense.query

    if search_category:
        expenses_query = expenses_query.filter(Expense.category.ilike(f"%{search_category}%"))
    if start_date:
        expenses_query = expenses_query.filter(Expense.date >= datetime.strptime(start_date, "%Y-%m-%d"))
    if end_date:
        expenses_query = expenses_query.filter(Expense.date <= datetime.strptime(end_date, "%Y-%m-%d"))

    expenses = expenses_query.order_by(Expense.date.desc()).all()

    return render_template('index.html', expenses=expenses)


@main.route('/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    from extensions import db
    from models import Expense
    e = Expense.query.get_or_404(expense_id)
    db.session.delete(e)
    db.session.commit()
    return redirect(url_for('main.index'))


@main.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    from extensions import db
    from models import Expense
    e = Expense.query.get_or_404(expense_id)
    
    if request.method == 'POST':
        e.amount = float(request.form['amount'])
        e.category = request.form['category']
        e.description = request.form.get('description', '')
        db.session.commit()
        return redirect(url_for('main.index'))
    
    # GET → render edit form
    return render_template('edit.html', expense=e)
