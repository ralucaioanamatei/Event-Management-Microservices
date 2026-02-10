import { BrowserRouter, Routes, Route, Navigate, Link, useLocation, useNavigate} from 'react-router-dom'
import { useState, useEffect } from "react";
import Login from "./components/Login";
import Register from "./components/Register";
import Events from "./components/Events";
import Packages from "./components/Packages";
import { logout, getUserInfo } from "./services/api";


function NavBar() {
  const [user, setUser] = useState(getUserInfo());
  const location = useLocation();
  const navigate = useNavigate();

  useEffect(() => {
    const timer = setTimeout(() => {
        const currentUser = getUserInfo();
        setUser(currentUser);
    }, 0);

    return () => clearTimeout(timer);
  }, [location.pathname]);

  const handleLogout = () => {
    logout();
    setUser(null);
    navigate("/login");
  };

  return (
   <nav style={{ background: "#f8f9fa", padding: "15px", borderBottom: "1px solid #ddd", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ display: "flex", gap: "20px" }}>
            <Link to="/events" style={{ textDecoration: "none", color: "#333", fontWeight: "bold" }}>Evenimente</Link>
            <Link to="/packages" style={{ textDecoration: "none", color: "#333", fontWeight: "bold" }}>Pachete</Link>
        </div>
        
        <div>
            {!user ? (
                <div style={{ display: "flex", gap: "10px" }}>
                    <Link to="/login" className="btn btn-primary">Login</Link>
                    <Link to="/register" className="btn btn-success">Register</Link>
                </div>
            ) : (
                <div style={{display: "flex", alignItems: "center", gap: "15px"}}>
                    <span style={{color: "#555"}}>Salut, <strong>{user.sub || user.email || "User"}</strong></span>
                    <button onClick={handleLogout} className="btn btn-danger">Logout</button>
                </div>
            )}
        </div>
    </nav>
  )

}
function App() {
  return (
    <BrowserRouter>
      <NavBar />
      <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/events" element={<Events />} />
            <Route path="/packages" element={<Packages />} />
            <Route path="/" element={<Navigate to="/events" />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App;
