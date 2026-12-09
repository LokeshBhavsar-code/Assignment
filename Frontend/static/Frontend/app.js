const ACCESS_TOKEN_KEY = 'motorlyAccessToken';
let accessToken = localStorage.getItem(ACCESS_TOKEN_KEY);

const loginCard = document.getElementById('login-card');
const vehicleCard = document.getElementById('vehicle-card');
const loginError = document.getElementById('login-error');
const saveMessage = document.getElementById('save-message');
const logoutButton = document.getElementById('logout-button');
const registerForm = document.getElementById('register-form');
const loginForm = document.getElementById('login-form');
const authSwitch = document.getElementById('auth-switch');

async function apiRequest(url, options = {}) {
  const headers = { Accept: 'application/json' };
  if (options.body) headers['Content-Type'] = 'application/json';
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;

  const response = await fetch(url, { ...options, headers });
  let data = {};
  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    const message = data.detail || Object.values(data).flat().join(' ') ||
      'Request failed. Please try again.';
    throw new Error(message);
  }
  return data;
}

function showVehicleForm() {
  loginCard.classList.add('hidden');
  vehicleCard.classList.remove('hidden');
  logoutButton.classList.remove('hidden');
}

function showAuthMode(mode) {
  const isLogin = mode === 'login';
  registerForm.classList.toggle('hidden', isLogin);
  loginForm.classList.toggle('hidden', !isLogin);
  document.getElementById('auth-title').textContent =
    isLogin ? 'Sign in' : 'Create your account';
  document.getElementById('auth-description').textContent =
    isLogin
      ? 'Sign in to save vehicle and expiry details to your account.'
      : 'Register first to save your vehicle and expiry details.';
  authSwitch.textContent = isLogin
    ? 'New here? Create an account'
    : 'Already registered? Sign in';
  loginError.textContent = '';
}

function clearLogin() {
  accessToken = null;
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  vehicleCard.classList.add('hidden');
  loginCard.classList.remove('hidden');
  logoutButton.classList.add('hidden');
  showAuthMode('register');
}

registerForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (!registerForm.reportValidity()) return;
  loginError.textContent = '';
  const values = Object.fromEntries(new FormData(event.currentTarget).entries());

  try {
    const result = await apiRequest('/users/register/', {
      method: 'POST',
      body: JSON.stringify(values),
    });
    accessToken = result.access;
    localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
    showVehicleForm();
  } catch (error) {
    loginError.textContent = error.message;
  }
});

loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (!loginForm.reportValidity()) return;
  loginError.textContent = '';
  const values = Object.fromEntries(new FormData(event.currentTarget).entries());

  try {
    const result = await apiRequest('/users/login/', {
      method: 'POST',
      body: JSON.stringify(values),
    });
    accessToken = result.access;
    localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
    showVehicleForm();
  } catch (error) {
    loginError.textContent = error.message;
  }
});

authSwitch.addEventListener('click', () => {
  showAuthMode(loginForm.classList.contains('hidden') ? 'login' : 'register');
});

document.getElementById('vehicle-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  saveMessage.textContent = '';
  saveMessage.classList.remove('error');
  const form = event.currentTarget;
  if (!form.reportValidity()) return;
  const values = Object.fromEntries(new FormData(form).entries());
  const vehicleData = {
    make: values.make,
    model: values.model,
    year: Number(values.year),
    registration_number: values.registration_number.trim().replace(/\s+/g, '').toUpperCase(),
    color: values.color,
  };

  try {
    const vehicle = await apiRequest('/api/vehicles/', {
      method: 'POST',
      body: JSON.stringify(vehicleData),
    });

    const documents = [
      { document_type: 'puc', expiry_date: values.puc_expiry },
      { document_type: 'insurance', expiry_date: values.insurance_expiry },
      { document_type: 'licence', expiry_date: values.licence_expiry },
    ];

    for (const document of documents) {
      await apiRequest('/api/vehicle-documents/', {
        method: 'POST',
        body: JSON.stringify({ vehicle: vehicle.id, ...document }),
      });
    }

    form.reset();
    saveMessage.textContent =
      `Saved ${vehicle.registration_number} and all three expiry dates.`;
  } catch (error) {
    saveMessage.textContent = error.message;
    saveMessage.classList.add('error');
  }
});

logoutButton.addEventListener('click', clearLogin);

async function restoreLogin() {
  if (!accessToken) return;
  try {
    await apiRequest('/users/profile/');
    showVehicleForm();
  } catch {
    clearLogin();
  }
}

restoreLogin();
