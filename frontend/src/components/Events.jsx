import { useEffect, useState} from "react";
import { getEvents, deleteResource, buyTicket, getUserInfo,createEvent } from "../services/api";

export default function Events() {
    const [data, setData] = useState(null);
    const [refresh, setRefresh] = useState(false);
    const [currentUrl, setCurrentUrl] = useState(null);
    const [newEvent, setNewEvent] = useState({ name: "", location: "", capacity: 100});

    const user = getUserInfo();

    useEffect(() => {
        const fetchData = async () => {
            try {
                const result = await getEvents(currentUrl);
                setData(result);
            } catch (e) {
                console.error("Eroare incarcare:", e);
            }
        };

        fetchData();
    }, [currentUrl, refresh]);

    const handleDelete = async (url) => {
        if(confirm("Sigur doriti sa stergeti? ")) { await deleteResource(url); setRefresh(!refresh);}
    };

    const handleBuy = async (eventId) => {
        if(!user) return alert("Trebuie sa va logati!");
        const url = `http://localhost:8001/api/client-manager/clients/${user.sub}/tickets`;
        try { await buyTicket(url, eventId); alert("Succes!"); setRefresh(!refresh); }
        catch(e) { alert(e.message); }
    };

    const handleCreate = async(e) => {
        e.preventDefault();
        try { await createEvent(newEvent); setRefresh(!refresh); } catch(err) { alert(err.message);}
    }

    if (!data) return <div>Se incarca...</div>;

    return (
        <div className="container">
            <h1>Evenimente</h1>
            
            {user?.role === 'owner-event' && (
                <div className="card" style={{ background: "#f9f9f9" }}>
                    <h3>Creează Eveniment</h3>
                    <form onSubmit={handleCreate} style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                        <input placeholder="Nume" value={newEvent.name} onChange={e=>setNewEvent({...newEvent, name:e.target.value})} required />
                        <input placeholder="Locatie" value={newEvent.location} onChange={e=>setNewEvent({...newEvent, location:e.target.value})} required />
                        <input type="number" placeholder="Capacitate" value={newEvent.capacity} onChange={e=>setNewEvent({...newEvent, capacity:parseInt(e.target.value)})} required />
                        <button type="submit" className="btn btn-primary">Adaugă</button>
                    </form>
                </div>
            )}

            <div style={{ display: "grid", gap: "15px" }}>
                {data.items?.map(ev => (
                    <div key={ev.id} className="card">
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                            <div>
                                <h3 style={{ margin: "0 0 5px 0" }}>{ev.name}</h3>
                                <p style={{ margin: 0, color: "#666" }}>Locație: {ev.location} | Locuri: {ev.capacity}</p>
                            </div>
                            <div style={{ display: "flex", gap: "10px" }}>
                                {ev._links?.delete && (
                                    <button onClick={()=>handleDelete(ev._links.delete)} className="btn btn-danger">
                                        Șterge
                                    </button>
                                )}
                                {user?.role === 'client' && (
                                    <button onClick={()=>handleBuy(ev.id)} className="btn btn-success">
                                        Cumpără
                                    </button>
                                )}
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            <div style={{marginTop:"20px", display:"flex", gap:"10px", justifyContent:"center"}}>
                <button 
                    className="btn btn-primary"
                    disabled={!data._links?.previous} 
                    onClick={() => setCurrentUrl(data._links.previous)}
                >
                    &laquo; Previous
                </button>
                <button 
                    className="btn btn-primary"
                    disabled={!data._links?.next} 
                    onClick={() => setCurrentUrl(data._links.next)} 
                >
                    Next &raquo;
                </button>
            </div>
        </div>
    );
}