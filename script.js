let loggedInAccount = null;

function resetDashboard() {
  loggedInAccount = null;
  document.getElementById('ownerName').textContent = '--';
  document.getElementById('currentBalance').textContent = '₹ 0.00';
  document.getElementById('displayAccountNo').textContent = '--';
  document.getElementById('balanceView').value = '₹ 0.00';
  document.getElementById('logoutBtn').hidden = true;
}

function formatCurrency(value) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR'
  }).format(value);
}

function validateAccountNumber(value) {
  if (!value || value <= 0) {
    throw new Error('Account number must be greater than 0');
  }
}

function validatePin(value) {
  const pin = String(value).trim();
  if (!pin || !/^\d{4}$/.test(pin)) {
    throw new Error('PIN must be exactly 4 digits');
  }
}

function validateAmount(value) {
  const amount = Number(value);
  if (!value || Number.isNaN(amount) || amount <= 0) {
    throw new Error('Amount must be greater than 0');
  }
}

function setMessage(elementId, text, isError = false) {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.textContent = text;
  el.style.color = isError ? '#ff9aa7' : '#9ce5ff';
}

async function apiRequest(url, payload) {
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(payload)
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.message || 'Request failed');
  }

  return data;
}

document.getElementById('createForm').addEventListener('submit', async (event) => {
  event.preventDefault();

  try {
    validateAccountNumber(document.getElementById('createAccountNo').value);
    validatePin(document.getElementById('createPin').value);
    validateAmount(document.getElementById('createAmount').value);

    const name = document.getElementById('createName').value.trim();
    if (!name) {
      throw new Error('Name is required');
    }

    const payload = {
      account_no: document.getElementById('createAccountNo').value,
      name,
      pin: document.getElementById('createPin').value,
      amount: document.getElementById('createAmount').value
    };

    const result = await apiRequest('/api/create-account', payload);
    setMessage('createMessage', result.message);
    event.target.reset();
  } catch (error) {
    setMessage('createMessage', error.message, true);
  }
});

document.getElementById('loginForm').addEventListener('submit', async (event) => {
  event.preventDefault();

  try {
    validateAccountNumber(document.getElementById('loginAccountNo').value);
    validatePin(document.getElementById('loginPin').value);

    const payload = {
      account_no: document.getElementById('loginAccountNo').value,
      pin: document.getElementById('loginPin').value
    };

    const result = await apiRequest('/api/login', payload);
    loggedInAccount = result.account;

    document.getElementById('ownerName').textContent = loggedInAccount.name;
    document.getElementById('displayAccountNo').textContent = loggedInAccount.account_no;
    document.getElementById('currentBalance').textContent = formatCurrency(loggedInAccount.balance);
    document.getElementById('balanceView').value = formatCurrency(loggedInAccount.balance);
    document.getElementById('logoutBtn').hidden = false;

    setMessage('loginMessage', 'Login successful');
    event.target.reset();
  } catch (error) {
    setMessage('loginMessage', error.message, true);
  }
});

document.getElementById('logoutBtn').addEventListener('click', () => {
  resetDashboard();
  setMessage('loginMessage', 'Logged out successfully');
  setMessage('detailsMessage', '');
  setMessage('depositMessage', '');
  setMessage('withdrawMessage', '');
});

document.getElementById('depositForm').addEventListener('submit', async (event) => {
  event.preventDefault();

  if (!loggedInAccount) {
    setMessage('depositMessage', 'Please login first', true);
    return;
  }

  try {
    validateAmount(document.getElementById('depositAmount').value);

    const payload = {
      account_no: loggedInAccount.account_no,
      amount: document.getElementById('depositAmount').value
    };

    const result = await apiRequest('/api/deposit', payload);
    setMessage('depositMessage', result.message);

    const accountData = await apiRequest('/api/details', { account_no: loggedInAccount.account_no });
    loggedInAccount = accountData.account;
    document.getElementById('currentBalance').textContent = formatCurrency(loggedInAccount.balance);
    document.getElementById('balanceView').value = formatCurrency(loggedInAccount.balance);
    event.target.reset();
  } catch (error) {
    setMessage('depositMessage', error.message, true);
  }
});

document.getElementById('withdrawForm').addEventListener('submit', async (event) => {
  event.preventDefault();

  if (!loggedInAccount) {
    setMessage('withdrawMessage', 'Please login first', true);
    return;
  }

  try {
    validateAmount(document.getElementById('withdrawAmount').value);

    const payload = {
      account_no: loggedInAccount.account_no,
      amount: document.getElementById('withdrawAmount').value
    };

    const result = await apiRequest('/api/withdraw', payload);
    setMessage('withdrawMessage', result.message);

    const accountData = await apiRequest('/api/details', { account_no: loggedInAccount.account_no });
    loggedInAccount = accountData.account;
    document.getElementById('currentBalance').textContent = formatCurrency(loggedInAccount.balance);
    document.getElementById('balanceView').value = formatCurrency(loggedInAccount.balance);
    event.target.reset();
  } catch (error) {
    setMessage('withdrawMessage', error.message, true);
  }
});

document.getElementById('detailsForm').addEventListener('submit', async (event) => {
  event.preventDefault();

  if (!loggedInAccount) {
    setMessage('detailsMessage', 'Please login first', true);
    return;
  }

  try {
    const accountData = await apiRequest('/api/details', { account_no: loggedInAccount.account_no });
    loggedInAccount = accountData.account;
    document.getElementById('ownerName').textContent = loggedInAccount.name;
    document.getElementById('displayAccountNo').textContent = loggedInAccount.account_no;
    document.getElementById('currentBalance').textContent = formatCurrency(loggedInAccount.balance);
    document.getElementById('balanceView').value = formatCurrency(loggedInAccount.balance);
    setMessage('detailsMessage', 'Account details loaded');
  } catch (error) {
    setMessage('detailsMessage', error.message, true);
  }
});
