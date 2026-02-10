import { useState } from "react";
import { registerUser} from "../services/api";
import { useNavigate, Link } from "react-router-dom";

export default function Register() {
    const [formData, setFormData] = useState({
        email: "",
        password: "",
        role: "client"
    });
    const [error, setError] = useState("");
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        try{
            await registerUser(formData.email, formData.password, formData.role);
            alert("Cont creat cu succes! Redirectionare catre login");
            navigate("/login");
        }catch (err) {
            setError(err.message);
        }
    };
    return (
    <div style={{ padding: "20px", maxWidth: "400px", margin: "50px auto", border: "1px solid #ccc", borderRadius: "8px" }}>
      <h2 style={{textAlign: "center"}}>Înregistrare</h2>
      {error && <div style={{ color: "red", marginBottom: "10px", textAlign: "center" }}>{error}</div>}
      
      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: "15px" }}>
          <label>Email</label>
          <input 
            type="email" 
            required 
            style={{ width: "100%", padding: "8px", marginTop: "5px" }}
            value={formData.email}
            onChange={e => setFormData({...formData, email: e.target.value})}
          />
        </div>

        <div style={{ marginBottom: "15px" }}>
          <label>Parolă</label>
          <input 
            type="password" 
            required 
            style={{ width: "100%", padding: "8px", marginTop: "5px" }}
            value={formData.password}
            onChange={e => setFormData({...formData, password: e.target.value})}
          />
        </div>

        <div style={{ marginBottom: "15px" }}>
          <label>Tip Cont (Pentru Testare)</label>
          <select 
            style={{ width: "100%", padding: "8px", marginTop: "5px" }}
            value={formData.role}
            onChange={e => setFormData({...formData, role: e.target.value})}
          >
            <option value="client">Client (Cumpărător)</option>
            <option value="owner-event">Organizator (Evenimente)</option>
          </select>
        </div>

        <button type="submit" style={{ width: "100%", padding: "10px", background: "#28a745", color: "white", border: "none", borderRadius: "5px", cursor: "pointer" }}>
          Creează Cont
        </button>
      </form>
      
      <p style={{ marginTop: "15px", textAlign: "center" }}>
        Ai deja cont? <Link to="/login">Loghează-te aici</Link>
      </p>
    </div>
  );

}