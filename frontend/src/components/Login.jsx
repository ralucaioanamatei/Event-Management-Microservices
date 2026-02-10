import { useState } from "react";
import { login, setToken } from "../services/api";
import { useNavigate } from "react-router-dom";

export default function Login() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            const data = await login(email, password);
            setToken(data.token);
            navigate("/events");

        } catch { setError("Datele de logare sunt incorecte!");}
    };

    return (
        <div style={{ padding: "20px", maxWidth: "300px", margin: "50px auto", border: "1px solid #ccc" }}>
            <h2>Login</h2>
            {error && <p style={{color:"red"}}>{error}</p>}
            <form onSubmit={handleSubmit}>
                <input type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} required style={{width:"100%", marginBottom: "10px"}} />
                <input type="password" placeholder="Parola" value={password} onChange={e => setPassword(e.target.value)} required style={{width:"100%", marginBottom: "10px"}} />
                <button type="submit" style={{width:"100%"}}>Intra</button>
            </form>
            </div>
    );
}