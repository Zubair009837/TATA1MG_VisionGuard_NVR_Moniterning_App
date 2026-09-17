import { useEffect, useMemo, useState } from "react";
import Loader from "../components/Loader";
import api from "../services/api";
import "./Users.css";
import { getUser } from "../services/auth";

const roleLabel = (role) => { const v=String(role||"").toLowerCase(); if(v.includes("admin"))return "Administrator"; if(v.includes("operator"))return "Operator"; if(v.includes("viewer"))return "Viewer"; return role||"User"; };
const userKey=(n,u)=>`${n.nvr_id}:${u.id}`;

export default function Users(){
 const [data,setData]=useState(null),[loading,setLoading]=useState(true),[query,setQuery]=useState(""),[filter,setFilter]=useState("ALL"),[selected,setSelected]=useState([]),[saving,setSaving]=useState(false),[message,setMessage]=useState(""),[error,setError]=useState("");
 const [nvrBulkCreate,setNvrBulkCreate]=useState({username:"",password:"",role:"Viewer"}),[nvrBulkBusy,setNvrBulkBusy]=useState(false);
 const [adminPassword,setAdminPassword]=useState(""),[adminBusy,setAdminBusy]=useState(false);
 const [nvrAdminPassword,setNvrAdminPassword]=useState({current:"",newPassword:"",confirm:""});
 const [nvrAdminBusy,setNvrAdminBusy]=useState(false);
 const [nvrAdminResults,setNvrAdminResults]=useState([]);
 const [appUsers,setAppUsers]=useState([]),[newUser,setNewUser]=useState({username:"",password:"",role:"Viewer"}),[appBusy,setAppBusy]=useState(false);
 const currentUser=getUser();
 const createNvrUserAll=async()=>{if(!nvrBulkCreate.username||nvrBulkCreate.password.length<6)return setError("Enter username and password (minimum 6 characters)");setNvrBulkBusy(true);setError("");setMessage("");try{const ids=(data?.nvrs||[]).map(n=>n.nvr_id);const r=await api.post("/nvr/users/bulk-create",{nvr_ids:ids,...nvrBulkCreate});setMessage(`✅ ${r.data.succeeded}/${r.data.total} NVRs: user created. ${r.data.failed?r.data.failed+" failed — see details below.":"All selected NVRs succeeded."}`);if(r.data.failed){setError((r.data.results||[]).filter(x=>!x.success).map(x=>`${x.nvr||("NVR-"+x.nvr_id)}: ${x.error||"Unknown error"}`).join(" | "))}setNvrBulkCreate({username:"",password:"",role:"Viewer"});await load()}catch(e){setError(e.response?.data?.detail||"Bulk user creation failed")}finally{setNvrBulkBusy(false)}};
 const deleteNvrUserAll=async()=>{const username=window.prompt("Enter the NVR username to delete from ALL 12 NVRs:");if(!username||!username.trim())return;const cleanUsername=username.trim();if(cleanUsername.toLowerCase()==="admin")return setError("The admin NVR account cannot be deleted.");if(!window.confirm(`Delete NVR user "${cleanUsername}" from ALL configured NVRs?\\n\\nThis will attempt deletion independently on every NVR.`))return;setNvrBulkBusy(true);setError("");setMessage("");try{const r=await api.post("/nvr/users/bulk-delete",{username:cleanUsername});setMessage(
  `✅ User "${cleanUsername}" — ` +
  `Deleted: ${r.data.deleted || 0}, ` +
  `Not Found: ${r.data.not_found || 0}, ` +
  `Failed: ${r.data.failed || 0} ` +
  `(Total NVRs: ${r.data.total || 0})`
);if(r.data.failed){setError((r.data.results||[]).filter(x=>!x.success).map(x=>`${x.nvr||("NVR-"+x.nvr_id)}: ${x.error||"Delete failed"}`).join(" | "))}setSelected([]);await load()}catch(e){setError(e.response?.data?.detail||"All-NVR user deletion failed")}finally{setNvrBulkBusy(false)}};
 const changeAdminPassword=async()=>{if(!adminPassword||adminPassword.length<6)return setError("Password must be at least 6 characters");setAdminBusy(true);setError("");setMessage("");try{const r=await api.put(`/auth/users/${encodeURIComponent(currentUser?.username)}/password`,{password:adminPassword});setMessage(`✅ Password changed for ${r.data.username}.`);setAdminPassword("")}catch(e){setError(e.response?.data?.detail||"Password change failed")}finally{setAdminBusy(false)}};
 const changeAllNvrAdminPasswords=async()=>{
   const current=nvrAdminPassword.current;
   const next=nvrAdminPassword.newPassword;
   const confirmPassword=nvrAdminPassword.confirm;

   if(!current)return setError("Enter the current NVR admin password.");
   if(next.length<6)return setError("New NVR admin password must be at least 6 characters.");
   if(next!==confirmPassword)return setError("New password and confirmation password do not match.");
   if(current===next)return setError("New password must be different from the current password.");

   if(!window.confirm(
     "Change the Hikvision ADMIN password on ALL configured NVRs?\n\n"+
     "This will process every configured NVR sequentially and verify each new password."
   ))return;

   setNvrAdminBusy(true);
   setError("");
   setMessage("");
   setNvrAdminResults([]);

   try{
     const r=await api.put("/nvr/admin-password/bulk-change",{
       current_password:current,
       new_password:next,
       confirm_password:confirmPassword
     });

     setNvrAdminResults(r.data.results||[]);

     setMessage(
       `🔐 NVR Admin Password — `+
       `Success: ${r.data.succeeded||0}, `+
       `Failed: ${r.data.failed||0}, `+
       `Total: ${r.data.total||0}`
     );

     if(r.data.failed){
       setError(
         (r.data.results||[])
         .filter(x=>!x.success)
         .map(x=>`${x.nvr||("NVR-"+x.nvr_id)}: ${x.error||"Password change failed"}`)
         .join(" | ")
       );
     }

     setNvrAdminPassword({
       current:"",
       newPassword:"",
       confirm:""
     });

     await load();

   }catch(e){
     setError(
       e.response?.data?.detail||
       e.message||
       "NVR admin password change failed"
     );
   }finally{
     setNvrAdminBusy(false);
   }
 };
 const load=async()=>{try{setError("");const r=await api.get("/nvr/users/summary");setData(r.data); const au=await api.get("/auth/users"); setAppUsers(au.data||[]);}catch(e){setError(e.response?.data?.detail||e.message||"Unable to load users");}finally{setLoading(false)}};
 useEffect(()=>{load();const t=setInterval(load,30000);return()=>clearInterval(t)},[]);
 const filtered=(data?.nvrs||[]).filter(n=>{if(filter!=="ALL"&&n.status!==filter)return false;const q=query.trim().toLowerCase();return !q||[n.nvr,n.ip,...(n.users||[]).map(u=>`${u.userName} ${u.role}`)].join(" ").toLowerCase().includes(q)});
 const allVisible=filtered.flatMap(n=>(n.users||[]).map(u=>({nvr_id:n.nvr_id,nvr:n.nvr,user_id:u.id,key:userKey(n,u)}))).filter(x=>x.user_id);
 const allSelected=allVisible.length>0&&allVisible.every(x=>selected.includes(x.key));
 const toggle=(x)=>setSelected(p=>p.includes(x.key)?p.filter(k=>k!==x.key):[...p,x.key]);
 const selectAll=()=>setSelected(allSelected?[]:allVisible.map(x=>x.key));
 const apply=async(changes)=>{if(!selected.length)return;setSaving(true);setMessage("");setError("");const items=[];for(const n of (data?.nvrs||[]))for(const u of (n.users||[])){const key=userKey(n,u);if(selected.includes(key)&&u.id)items.push({nvr_id:n.nvr_id,nvr:n.nvr,user_id:u.id,changes})}try{const r=await api.put("/nvr/users/bulk-update",{items});setMessage(`${r.data.succeeded}/${r.data.total} user changes applied.`);if(r.data.failed)setError(r.data.results.filter(x=>!x.success).map(x=>`${x.nvr}: ${x.error}`).join(" | "));setSelected([]);await load()}catch(e){setError(e.response?.data?.detail||e.message||"Bulk user update failed")}finally{setSaving(false)}};
 if(loading&&!data)return <Loader text="Loading NVR Users..."/>;
 const online=data?.online_nvrs??0, configured=data?.configured_nvrs??0,totalUsers=data?.total_users??0;
 return <div className="vg-page vg-users-page">
  <div className="vg-page-header"><div><div className="vg-eyebrow">ACCESS & SECURITY</div><h1>NVR User Management</h1><p>Centralized user inventory across all NVRs with single-user and multi-NVR bulk controls.</p></div><button className="vg-primary-btn" onClick={load}>↻ Refresh Users</button></div>
  {message&&<div className="vg-success-banner">✓ {message}</div>}{error&&<div className="vg-user-error vg-page-error">{error}</div>}
  <section className="vg-app-users-panel"><div className="vg-app-users-head"><div><div className="vg-eyebrow">ADMIN SECURITY</div><h2>Administrator Password</h2><p>Change the currently signed-in VisionGuard administrator password directly from the dashboard.</p></div></div><div className="vg-app-user-layout"><div className="vg-app-user-list"><div className="vg-app-user-row"><div><strong>Signed-in account</strong><small>{currentUser?.username||"—"} • {currentUser?.role||"—"}</small></div><div style={{display:"flex",gap:8,flex:1,maxWidth:520}}><input className="form-control" type="password" value={adminPassword} onChange={e=>setAdminPassword(e.target.value)} placeholder="New password (min 6 chars)"/><button className="vg-primary-btn" onClick={changeAdminPassword} disabled={adminBusy}>{adminBusy?"Saving…":"Change Password"}</button></div></div></div></div></section><section className="vg-app-users-panel">
   <div className="vg-app-users-head">
    <div>
     <div className="vg-eyebrow">NVR ADMIN SECURITY</div>
     <h2>Change Admin Password — All NVRs</h2>
     <p>Change the built-in Hikvision administrator password across all configured NVRs. Each NVR is processed and verified independently.</p>
    </div>
   </div>

   <div className="vg-app-user-layout">
    <div className="vg-app-user-list">
     <div className="row g-2 align-items-end">

      <div className="col-md-4">
       <label className="form-label">Current NVR Admin Password</label>
       <input
        className="form-control"
        type="password"
        autoComplete="current-password"
        value={nvrAdminPassword.current}
        onChange={e=>setNvrAdminPassword({...nvrAdminPassword,current:e.target.value})}
        placeholder="Current admin password"
       />
      </div>

      <div className="col-md-4">
       <label className="form-label">New Admin Password</label>
       <input
        className="form-control"
        type="password"
        autoComplete="new-password"
        value={nvrAdminPassword.newPassword}
        onChange={e=>setNvrAdminPassword({...nvrAdminPassword,newPassword:e.target.value})}
        placeholder="New password (min 6 chars)"
       />
      </div>

      <div className="col-md-4">
       <label className="form-label">Confirm New Password</label>
       <input
        className="form-control"
        type="password"
        autoComplete="new-password"
        value={nvrAdminPassword.confirm}
        onChange={e=>setNvrAdminPassword({...nvrAdminPassword,confirm:e.target.value})}
        placeholder="Confirm new password"
       />
      </div>

      <div className="col-12 mt-2">
       <button
        className="vg-primary-btn w-100"
        onClick={changeAllNvrAdminPasswords}
        disabled={nvrAdminBusy}
       >
        {nvrAdminBusy
         ? "Changing Admin Passwords..."
         : "🔐 Change Admin Password on All 12 NVRs"}
       </button>
      </div>

     </div>

     {nvrAdminResults.length>0&&
      <div style={{marginTop:16}}>
       <strong>NVR Password Change Results</strong>

       <div style={{
        display:"grid",
        gridTemplateColumns:"repeat(auto-fit,minmax(240px,1fr))",
        gap:8,
        marginTop:10
       }}>
        {nvrAdminResults.map((x,i)=>
         <div
          key={`${x.nvr_id}-${i}`}
          style={{
           padding:"10px 12px",
           border:"1px solid rgba(255,255,255,.12)",
           borderRadius:8
          }}
         >
          <strong>
           {x.success?"✓":"✕"} {x.nvr||`NVR-${x.nvr_id}`}
          </strong>

          <div style={{fontSize:12,opacity:.75,marginTop:4}}>
           {x.ip||""}
          </div>

          <div style={{fontSize:12,marginTop:4}}>
           {x.success
            ? "Password changed and verified"
            : (x.error||"Password change failed")}
          </div>
         </div>
        )}
       </div>
      </div>
     }
    </div>
   </div>
  </section>

<section className="vg-app-users-panel"><div className="vg-app-users-head"><div><div className="vg-eyebrow">MULTI-NVR PROVISIONING</div><h2>Create Same User on All NVRs</h2><p>Create one identical username/password across the configured NVRs, or delete selected NVR accounts together.</p></div></div><div className="vg-app-user-layout"><div className="vg-app-user-list"><div className="row g-2 align-items-end"><div className="col-md-3"><label className="form-label">Username</label><input className="form-control" value={nvrBulkCreate.username} onChange={e=>setNvrBulkCreate({...nvrBulkCreate,username:e.target.value})}/></div><div className="col-md-3"><label className="form-label">Password</label><input className="form-control" type="password" value={nvrBulkCreate.password} onChange={e=>setNvrBulkCreate({...nvrBulkCreate,password:e.target.value})}/></div><div className="col-md-2"><label className="form-label">Role</label><select className="form-select" value={nvrBulkCreate.role} onChange={e=>setNvrBulkCreate({...nvrBulkCreate,role:e.target.value})}><option>Viewer</option><option>Operator</option><option>Administrator</option></select></div><div className="col-md-2"><button className="vg-primary-btn w-100" onClick={createNvrUserAll} disabled={nvrBulkBusy}>Create on All</button></div><div className="col-md-2"><button className="btn btn-outline-danger w-100" onClick={deleteNvrUserAll} disabled={nvrBulkBusy}>Delete from All NVRs</button></div></div></div></div></section><section className="vg-app-users-panel">
   <div className="vg-app-users-head"><div><div className="vg-eyebrow">APPLICATION ACCESS</div><h2>VisionGuard Application Users</h2><p>Separate login accounts and roles for this application. NVR credentials remain independent.</p></div><span className="vg-app-user-role">Signed in: <b>{currentUser?.username}</b> • {currentUser?.role}</span></div>
   <div className="vg-app-user-layout">
    <div className="vg-app-user-list">
      {appUsers.map(u=><div className="vg-app-user-row" key={u.username}><div><strong>{u.username}</strong><small>{u.role} • {u.enabled ? "Active" : "Disabled"}</small></div><span className={u.enabled?"active":"disabled"}>{u.enabled?"ACTIVE":"DISABLED"}</span>{u.username!==currentUser?.username&&<button onClick={async()=>{if(!confirm(`Delete application user ${u.username}?`))return;try{await api.delete(`/auth/users/${encodeURIComponent(u.username)}`);setMessage(`Application user ${u.username} deleted.`);await load();}catch(e){setError(e.response?.data?.detail||e.message)}}}>Delete</button>}</div>)}
    </div>
    <form className="vg-app-user-form" onSubmit={async e=>{e.preventDefault();setAppBusy(true);setMessage("");setError("");try{await api.post("/auth/users",newUser);setMessage(`Application user ${newUser.username} created.`);setNewUser({username:"",password:"",role:"Viewer"});await load();}catch(e){setError(e.response?.data?.detail||e.message||"Unable to create user")}finally{setAppBusy(false)}}}>
      <h3>Create Application User</h3><input required minLength="3" value={newUser.username} onChange={e=>setNewUser({...newUser,username:e.target.value})} placeholder="Username"/><input required minLength="6" type="password" value={newUser.password} onChange={e=>setNewUser({...newUser,password:e.target.value})} placeholder="Temporary password"/><select value={newUser.role} onChange={e=>setNewUser({...newUser,role:e.target.value})}><option>Viewer</option><option>Operator</option><option>Administrator</option></select><button disabled={appBusy}>{appBusy?"Creating…":"CREATE USER"}</button>
    </form>
   </div>
  </section>
  <div className="vg-stat-grid"><div className="vg-stat-card"><span>Total Accounts</span><strong>{totalUsers}</strong><small>Across all configured NVRs</small></div><div className="vg-stat-card"><span>NVR Availability</span><strong className="success">{online}/{configured}</strong><small>NVRs currently online</small></div><div className="vg-stat-card"><span>Selected Accounts</span><strong>{selected.length}</strong><small>Ready for bulk action</small></div></div>
  <div className="vg-toolbar-card"><div className="vg-search-wrap"><span>⌕</span><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search NVR, IP, username or role..."/></div><div className="vg-filter-group">{["ALL","ONLINE","ERROR"].map(x=><button key={x} className={filter===x?"active":""} onClick={()=>setFilter(x)}>{x}</button>)}</div><button className="vg-select-btn" onClick={selectAll}>{allSelected?"Clear Visible":"Select Visible"}</button></div>
  <div className="vg-bulk-bar"><span>{selected.length} selected</span><button disabled={!selected.length||saving} onClick={()=>apply({enabled:true})}>Enable Selected</button><button disabled={!selected.length||saving} onClick={()=>apply({enabled:false})}>Disable Selected</button><select disabled={!selected.length||saving} defaultValue="" onChange={e=>{if(e.target.value)apply({role:e.target.value});e.target.value=""}}><option value="">Change Role…</option><option value="Administrator">Administrator</option><option value="Operator">Operator</option><option value="Viewer">Viewer</option></select><small>Password changes are intentionally not bulk-enabled for safety.</small></div>
  <div className="vg-user-grid">{filtered.map(nvr=><section className="vg-user-card" key={nvr.nvr}><header className="vg-user-card-head"><div><div className="vg-nvr-title"><span className={`vg-status-dot ${nvr.status==="ONLINE"?"online":"offline"}`}/>{nvr.nvr}</div><div className="vg-nvr-ip">{nvr.ip||"IP unavailable"}</div></div><span className={`vg-status-pill ${nvr.status==="ONLINE"?"online":"offline"}`}>{nvr.status||"UNKNOWN"}</span></header><div className="vg-user-summary"><div><span>Users</span><strong>{nvr.user_count??0}</strong></div><div><span>Access</span><strong>{nvr.status==="ONLINE"?"Active":"Review"}</strong></div></div>{nvr.error&&<div className="vg-user-error">{nvr.error}</div>}<div className="vg-user-table-wrap"><table className="vg-user-table"><thead><tr><th></th><th>Username</th><th>Role</th><th>Status</th></tr></thead><tbody>{(nvr.users||[]).length?nvr.users.map((u,i)=>{const enabled=String(u.enabled).toLowerCase()!=="false",key=userKey(nvr,u);return <tr key={`${nvr.nvr}-${u.id||i}`}><td><input type="checkbox" checked={selected.includes(key)} onChange={()=>toggle({nvr_id:nvr.nvr_id,nvr:nvr.nvr,user_id:u.id,key})} disabled={!u.id}/></td><td><strong>{u.userName||"—"}</strong></td><td><span className="vg-role-badge">{roleLabel(u.role)}</span></td><td><span className={`vg-enabled ${enabled?"yes":"no"}`}>{enabled?"Active":"Disabled"}</span></td></tr>}) : <tr><td colSpan="4" className="vg-empty-cell">No user accounts returned by this NVR.</td></tr>}</tbody></table></div></section>)}</div>
 </div>;
}
