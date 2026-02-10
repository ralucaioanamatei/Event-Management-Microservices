import { useEffect, useState } from "react";
import { getPackages, createPackage, deleteResource, getUserInfo } from "../services/api";

export default function Packages() {
    const [data, setData] = useState(null);
    const [refresh, setRefresh] = useState(false);
    const [newPkg, setNewPkg] = useState({ name: "", location: "", description: "", capacity: 50 });
    
    const user = getUserInfo();

    useEffect(() => {
        getPackages()
            .then(result => setData(result))
            .catch(err => console.error(err));
    }, [refresh]);


    const handleDelete = async (url) => {
        if(confirm("Sigur doriți să ștergeți acest pachet?")) {
            try {
                await deleteResource(url);
                setRefresh(!refresh); 
            } catch (err) {
                alert(err.message);
            }
        }
    }

    const handleCreate = async (e) => {
        e.preventDefault();
        try {
            await createPackage(newPkg);
            setRefresh(!refresh);
            setNewPkg({ name: "", location: "", description: "", capacity: 50 }); 
            alert("Pachet creat cu succes!");
        } catch (err) {
            alert(err.message);
        }
    };

    if (!data) return <div>Se încarcă pachetele...</div>;

    return (
        <div className="container">
            <h1>Pachete de Evenimente</h1>

            {user?.role === 'owner-event' && (
                <div className="card" style={{ background: "#f0f8ff" }}>
                    <h3>Adaugă Pachet Nou</h3>
                    <form onSubmit={handleCreate} style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px" }}>
                        <input placeholder="Nume Pachet" required value={newPkg.name} onChange={e => setNewPkg({...newPkg, name: e.target.value})} />
                        <input placeholder="Locație" required value={newPkg.location} onChange={e => setNewPkg({...newPkg, location: e.target.value})} />
                        <input placeholder="Descriere" value={newPkg.description} onChange={e => setNewPkg({...newPkg, description: e.target.value})} />
                        <input type="number" placeholder="Capacitate" required value={newPkg.capacity} onChange={e => setNewPkg({...newPkg, capacity: parseInt(e.target.value)})} />
                        
                        <div style={{ gridColumn: "1 / -1" }}>
                             <button type="submit" className="btn btn-primary btn-block">Creează Pachet</button>
                        </div>
                    </form>
                </div>
            )}


            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: "20px" }}>
                {data.items?.map(pkg => (
                    <div key={pkg.id} className="card">
                        <h3 style={{marginTop:0}}>{pkg.name}</h3>
                        <p><strong>Locație:</strong> {pkg.location}</p>
                        <p><strong>Capacitate:</strong> {pkg.capacity}</p>
                        <p style={{color:"#555"}}><em>{pkg.description}</em></p>
                        
                        <div style={{ marginTop: "15px" }}>
                            {pkg._links?.delete && (
                                <button onClick={() => handleDelete(pkg._links.delete)} className="btn btn-danger btn-block">
                                    Șterge Pachet
                                </button>
                            )}
                        </div>
                    </div>
                ))}
            </div>
             <div style={{marginTop:"20px", display:"flex", gap:"10px", justifyContent:"center"}}>
                {data._links?.previous && <button className="btn btn-primary">Previous</button>}
                {data._links?.next && <button className="btn btn-primary">Next</button>}
            </div>
        </div>
    );
}