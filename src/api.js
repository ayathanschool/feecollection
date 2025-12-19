// src/api.js
// --- Python FastAPI Backend URL ---
// In development, connect directly to Python backend
// In production, use the deployed backend URL
export const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";
  
// Note: 
// - Dev: Connect to local Python server at http://localhost:8000
// - Production: Set VITE_API_URL environment variable to your deployed backend URL

// Your API key (must match API_KEY in Python backend .env file)
// Prefer env var VITE_API_KEY; fallback to default
const API_KEY = import.meta.env.VITE_API_KEY || "feemgr-2025";

/* -------------------- API helpers for Python FastAPI backend -------------------- */
// GET: Simple fetch with JSON response
async function getJSON(path) {
  try {
    const url = path.startsWith('http') ? path : `${BASE_URL}${path}`;
    const res = await fetch(url, { 
      cache: "no-store",
      headers: {
        "Accept": "application/json"
      }
    });
    const txt = await res.text();
    if (!res.ok) throw new Error(`HTTP ${res.status}: ${txt}`);
    try {
      const j = JSON.parse(txt);
      if (!j.ok) throw new Error(j.error || j.detail || "API error");
      return j.data;
    } catch (parseErr) {
      const snippet = txt.slice(0, 160).replace(/\s+/g, ' ').trim();
      throw new Error(`Unexpected response: ${snippet || 'empty body'}`);
    }
  } catch (error) {
    console.error("API Error:", error);
    const errMsg = String(error.message || '').toLowerCase();
    
    if (errMsg.includes("invalid_api_key")) {
      throw new Error(
        "Invalid API key. The key doesn't match the backend. " + 
        "Check VITE_API_KEY in frontend and API_KEY in backend/.env file."
      );
    }
    
    if (errMsg.includes("failed to fetch") || errMsg.includes("networkerror")) {
      throw new Error(
        "Network error. Could not connect to backend. Check: " +
        "1) Backend server is running (python main.py), " +
        "2) Backend URL is correct: " + BASE_URL
      );
    }
    
    throw new Error(`API Error: ${error.message}`);
  }
}

// POST: Standard JSON POST request
async function postJSON(endpoint, body) {
  try {
    const url = endpoint.startsWith('http') ? endpoint : `${BASE_URL}${endpoint}`;
    console.log("Sending request to:", url, "with payload:", body);
    const res = await fetch(url, {
      method: "POST",
      headers: { 
        "Content-Type": "application/json",
        "Accept": "application/json"
      },
      body: JSON.stringify(body),
    });
    const txt = await res.text();
    console.log("Raw API response:", txt);
    if (!res.ok) throw new Error(`HTTP ${res.status}: ${txt}`);
    try {
      const j = JSON.parse(txt);
      if (j.ok === false) throw new Error(j.error || j.detail || "API error");
      return j;
    } catch (parseErr) {
      console.error("Parse error:", parseErr);
      const snippet = txt.slice(0, 160).replace(/\s+/g, ' ').trim();
      throw new Error(`Unexpected response: ${snippet || 'empty body'}`);
    }
  } catch (error) {
    console.error("API Error:", error);
    const errMsg = String(error.message || '').toLowerCase();
    
    if (errMsg.includes("invalid_api_key")) {
      throw new Error(
        "Invalid API key. Check VITE_API_KEY in frontend and API_KEY in backend/.env"
      );
    }
    
    if (errMsg.includes("failed to fetch") || errMsg.includes("networkerror")) {
      throw new Error(
        "Network error. Could not connect to backend. " +
        "Make sure Python backend is running: python main.py"
      );
    }
    
    throw new Error(`API Error: ${error.message}`);
  }
}

/* -------------------- Public API -------------------- */
export const getStudents     = () => getJSON(`/students?key=${API_KEY}`);
export const getFeeHeads     = () => getJSON(`/feeheads?key=${API_KEY}`);
export const getTransactions = () => getJSON(`/transactions?key=${API_KEY}`);

// Check if a specific fee has already been paid for a student
export function checkPaymentStatus(admNo, feeHead) {
  return fetch(`${BASE_URL}/checkPayment?admNo=${encodeURIComponent(admNo)}&feeHead=${encodeURIComponent(feeHead)}&key=${API_KEY}`, { 
    cache: "no-store",
    headers: { "Accept": "application/json" }
  })
    .then(res => res.json())
    .then(data => {
      console.log("Payment status check:", data);
      return data;
    });
}

// Get comprehensive fee status for a student
export function getStudentFeeStatus(admNo) {
  return fetch(`${BASE_URL}/studentFeeStatus?admNo=${encodeURIComponent(admNo)}&key=${API_KEY}`, { 
    cache: "no-store",
    headers: { "Accept": "application/json" }
  })
    .then(res => res.json())
    .then(data => {
      console.log("Student fee status:", data);
      return data;
    });
}

export function addPaymentBatch(payload) {
  return postJSON(`/addPaymentBatch?key=${API_KEY}`, payload)
    .then(r => {
      console.log("Payment batch response:", r);
      // Handle the response - expect a simple object with ok, receiptNo, date
      if (r && r.ok) {
        return {
          receiptNo: r.receiptNo || '',
          date: r.date || '',
          ok: true
        };
      }
      
      // Special handling for fully paid items
      if (r?.error === 'already_fully_paid') {
        const error = new Error(`${r.message || 'These fees have already been fully paid'}. Please remove them and try again.`);
        error.paidItems = r.fullyPaidItems || [];
        error.isDuplicatePayment = true;
        throw error;
      }
      
      throw new Error(r?.error || "Payment failed with unknown error");
    })
    .catch(err => {
      console.error("Payment batch error:", err);
      if (err.isDuplicatePayment) {
        throw err; // Re-throw the enhanced error with our custom properties
      }
      throw new Error(err.message || "Failed to process payment");
    });
}

export function voidReceipt(receiptNo) {
  return postJSON(`/voidReceipt?key=${API_KEY}`, { receiptNo });
}

export function unvoidReceipt(receiptNo) {
  return postJSON(`/unvoidReceipt?key=${API_KEY}`, { receiptNo });
}

// Process bulk payments for multiple students (legacy)
export function bulkPayment(payload) {
  return postJSON(`/bulkPayment?key=${API_KEY}`, payload)
    .then(r => {
      console.log("Bulk payment response:", r);
      if (r && r.ok) {
        return {
          results: r.results || [],
          successCount: r.successCount || 0,
          totalCount: r.totalCount || 0,
          date: r.date || '',
          ok: true
        };
      }
      
      throw new Error(r?.error || r?.message || "Bulk payment failed with unknown error");
    })
    .catch(err => {
      console.error("Bulk payment error:", err);
      throw new Error(err.message || "Failed to process bulk payments");
    });
}

// New enhanced bulk payment processor that uses the existing bulkPayment action
export function processBulkPayment(payload) {
  return postJSON(`/bulkPayment?key=${API_KEY}`, payload)
    .then(r => {
      console.log("Enhanced bulk payment response:", r);
      if (r && r.ok) {
        return {
          receiptsGenerated: r.receiptsGenerated || 0,
          successfulPayments: r.successfulPayments || [],
          failedPayments: r.failedPayments || [],
          date: r.date || '',
          ok: true
        };
      }
      
      throw new Error(r?.error || r?.message || "Bulk payment failed with unknown error");
    })
    .catch(err => {
      console.error("Enhanced bulk payment error:", err);
      throw new Error(err.message || "Failed to process bulk payments");
    });
}

/* -------------------- Login with Python backend --------------------
Usage patterns supported by Login.jsx:
- login("account-2025") - Quick access code (fallback)
- login({ code: "teacher-7A" }) - Quick access code (fallback)
- login({ username: "admin", password: "admin123" }) - Database login (primary)

Default user from migration:
- username: "admin", password: "admin123", role: "admin"
-------------------------------------------------------------------------- */
export async function login(input) {
  // Try database login first if we have username/password
  if (input && typeof input === 'object' && (input.username || input.password)) {
    try {
      const res = await postJSON(`/login?key=${API_KEY}`, { 
        username: input.username || '', 
        password: input.password || ''
      });
      // Server returns { ok: true, result: { name, role, class, permissions } }
      if (res && res.ok && res.result) return res.result;
      throw new Error(res?.error || 'Invalid credentials');
    } catch (err) {
      console.error('Server login failed:', err);
      throw new Error(err.message || 'Login failed');
    }
  }

  // Fallback: Quick access codes (for backward compatibility)
  let code = "";
  if (typeof input === "string") code = input;
  else if (input && typeof input === "object") {
    code = input.code || input.password || "";
  }

  code = String(code || "").trim().toLowerCase();
  if (!code) throw new Error("Enter username and password");

  // Quick access codes
  if (code === "principal-2025") {
    return { name: "Principal", role: "admin", class: "", permissions: [] };
  }
  if (code === "account-2025" || code === "accounts-2025") {
    return { name: "Accounts", role: "account", class: "", permissions: [] };
  }
  if (code.startsWith("teacher-")) {
    const cls = code.replace("teacher-", "").toUpperCase();
    if (!cls) throw new Error("Teacher code must include class, e.g., teacher-7A");
    return { name: `Teacher ${cls}`, role: "teacher", class: cls, permissions: [] };
  }

  throw new Error("Invalid credentials. Use username: admin, password: admin123");
}
