import { jwtDecode } from "jwt-decode";

const GATEWAY_URL = "http://localhost:8080";       
const EVENT_SERVICE_BASE = "http://localhost:8000"; 
const CLIENT_SERVICE_BASE = "http://localhost:8001"; 

export const getToken = () => localStorage.getItem("token");
export const setToken = (token) => localStorage.setItem("token", token);
export const logout = () => {
    localStorage.removeItem("token");
    window.location.href = "/login";
};

export const getUserInfo = () => {
    const token = getToken();
    if (!token) return null;
    try { return jwtDecode(token); } catch { return null; }
};

const getFullUrl = (url) => {
    if (url.startsWith("http")) return url;

    if (url.startsWith("/api/event-manager")) {
        return `${EVENT_SERVICE_BASE}${url}`;
    }

    if (url.startsWith("/api/client-manager")) {
        return `${CLIENT_SERVICE_BASE}${url}`;
    }

    return `${GATEWAY_URL}${url}`;
};

const authenticatedFetch = async (url, options = {}) => {
    const fullUrl = getFullUrl(url);
    const token = getToken();
    
    const headers = {
        "Content-Type": "application/json",
        ...options.headers,
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };

    const response = await fetch(fullUrl, { ...options, headers });
    
    if (response.status === 401) logout();
    return response;
};

export const deleteResource = async (url) => {
    const response = await authenticatedFetch(url, {
        method: 'DELETE'
    });

    if (!response.ok) {
        const contentType = response.headers.get("content-type");
        if (contentType && contentType.includes("application/json")) {
            const errorData = await response.json();
            throw new Error(errorData.detail || "Eroare stergere");
        } else {
            throw new Error(`Eroare server: ${response.status}`);
        }
    }
    return true;
};

export const login = async (email, password) => {
    const res = await fetch(`${GATEWAY_URL}/api/idm/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
    });
    if (!res.ok) throw new Error("Login failed");
    return res.json();
};

export const registerUser = async (email, password, role) => {
    const res = await fetch(`${GATEWAY_URL}/api/idm/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, role })
    });

    if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || "Inregistrare nereusita");
    }
    return res.json();
};


export const getPackages = async () => {
    const res = await authenticatedFetch("/api/event-manager/event-packets/?page=1&items_per_page=10");
    return res.json();
};

export const createPackage = async (data) => {
    const res = await authenticatedFetch("/api/event-manager/event-packets/", {
        method: "POST",
        body: JSON.stringify(data)
    });
    if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Eroare creare pachet");
    }
    return res.json();
};


export const getEvents = async (url) => {
    const targetUrl = url || "/api/event-manager/events/?page=1&items_per_page=5";
    const res = await authenticatedFetch(targetUrl);
    return res.json();
};

export const createEvent = async (data) => {
    const res = await authenticatedFetch("/api/event-manager/events/", {
        method: "POST", 
        body: JSON.stringify(data)
    });
    
    if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Eroare creare eveniment");
    }
    return res.json();
}

export const buyTicket = async (url, eventId) => {
    const res = await authenticatedFetch(url, {
        method: "POST", 
        body: JSON.stringify({ event_id: eventId })
    });
    if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Eroare la cumparare bilet");
    }
    return res.json();
}