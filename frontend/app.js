document.addEventListener('DOMContentLoaded', () => {
  const incomeEl = document.getElementById('income-amount');
  const expenseEl = document.getElementById('expense-amount');
  const balanceEl = document.getElementById('balance-amount');
  const tableBody = document.querySelector('#transactions-table tbody');
  const form = document.getElementById('transaction-form');
  const toast = document.getElementById('toast');

  const showToast = (msg, type = 'success') => {
    toast.textContent = msg;
    toast.className = type === 'error' ? 'toast' : 'toast';
    toast.classList.remove('hidden');
    setTimeout(() => toast.classList.add('hidden'), 3000);
  };

  const escapeHtml = (str) => {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  };

  const loadSummary = async () => {
    try {
      const data = await api.getSummary();
      incomeEl.textContent = `$${data.total_income.toFixed(2)}`;
      expenseEl.textContent = `$${data.total_expense.toFixed(2)}`;
      balanceEl.textContent = `$${data.balance.toFixed(2)}`;
    } catch (e) {
      showToast(e.message, 'error');
    }
  };

  const loadTransactions = async () => {
    try {
      const transactions = await api.getTransactions();
      tableBody.innerHTML = '';
      transactions.forEach((t) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td>${escapeHtml(t.title)}</td>
          <td>$${t.amount.toFixed(2)}</td>
          <td>${escapeHtml(t.category)}</td>
          <td>${escapeHtml(t.type)}</td>
          <td>${t.date}</td>
          <td><button data-id="${t.id}">Delete</button></td>
        `;
        tableBody.appendChild(tr);
      });
    } catch (e) {
      showToast(e.message, 'error');
    }
  };

  const refresh = async () => {
    await loadSummary();
    await loadTransactions();
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(form);
    const data = {
      title: formData.get('title'),
      amount: parseFloat(formData.get('amount')),
      category: formData.get('category'),
      type: formData.get('type'),
      date: formData.get('date'),
    };
    try {
      await api.addTransaction(data);
      showToast('Transaction added');
      form.reset();
      await refresh();
    } catch (err) {
      showToast(err.message, 'error');
    }
  });

  tableBody.addEventListener('click', async (e) => {
    if (e.target.tagName === 'BUTTON') {
      const id = e.target.dataset.id;
      if (confirm('Delete this transaction?')) {
        try {
          await api.deleteTransaction(id);
          showToast('Deleted');
          await refresh();
        } catch (err) {
          showToast(err.message, 'error');
        }
      }
    }
  });

  refresh();
});
