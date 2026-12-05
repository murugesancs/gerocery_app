import React,{useState} from "react"; import api from "./api";
export default function Auth({onLogin}){
 const [mode,setMode]=useState("login"),[f,setF]=useState({username:"",email:"",phone:"",password:"",otp:"",new_password:""}),[msg,setMsg]=useState(""),[err,setErr]=useState("");
 const ch=e=>setF({...f,[e.target.name]:e.target.value});
 async function submit(e){e.preventDefault();setMsg("");setErr("");let path="",data=f;
 if(mode==="login")path="/token/"; if(mode==="register")path="/auth/register/send-otp/"; if(mode==="verifyReg")path="/auth/register/verify-otp/"; if(mode==="forgot")path="/auth/password/send-otp/"; if(mode==="verifyReset")path="/auth/password/verify-otp/"; if(mode==="reset")path="/auth/password/reset/";
 try{const r=await api.post(path,data);if(mode==="login"){localStorage.setItem("access",r.data.access);localStorage.setItem("refresh",r.data.refresh);onLogin();return;}setMsg(r.data.detail);if(mode==="reset")setMode("login");}catch(e){setErr(e.response?.data?.detail||"Request failed.");}}
 const title={login:"Welcome back",register:"Create customer account",verifyReg:"Verify email OTP",forgot:"Forgot password",verifyReset:"Verify reset OTP",reset:"Set new password"}[mode];
 return <form className="login" onSubmit={submit}><div className="brand">🥬 FreshMart</div><h2>{title}</h2>
 {mode==="register"&&<><input name="username" placeholder="Full name" value={f.username} onChange={ch} required/><input name="phone" placeholder="Phone" value={f.phone} onChange={ch}/></>}
 {<input type="email" name="email" placeholder="Email address" value={f.email} onChange={ch} required/>}
 {(["login","register"].includes(mode))&&<input type="password" name="password" placeholder="Password (8+ characters)" value={f.password} onChange={ch} required minLength="8"/>}
 {(["verifyReg","verifyReset"].includes(mode))&&<input name="otp" placeholder="6-digit OTP" inputMode="numeric" maxLength="6" value={f.otp} onChange={ch} required/>}
 {mode==="reset"&&<input type="password" name="new_password" placeholder="New password" value={f.new_password} onChange={ch} required minLength="8"/>}
 <button>{({login:"Login",register:"Send OTP",verifyReg:"Verify OTP",forgot:"Send reset OTP",verifyReset:"Verify OTP",reset:"Reset password"})[mode]}</button>
 {msg&&<p className="success">{msg}</p>}{err&&<p className="error">{err}</p>}
 <div className="auth-links">{mode==="login"&&<><button type="button" className="link" onClick={()=>setMode("register")}>Create account</button><button type="button" className="link" onClick={()=>setMode("forgot")}>Forgot password?</button></>}{mode==="register"&&<button type="button" className="link" onClick={()=>setMode("verifyReg")}>I received OTP</button>}{mode==="forgot"&&<button type="button" className="link" onClick={()=>setMode("verifyReset")}>I received OTP</button>}{mode==="verifyReset"&&<button type="button" className="link" onClick={()=>setMode("reset")}>Continue to reset</button>}{!['login','register'].includes(mode)&&<button type="button" className="link" onClick={()=>setMode("login")}>Back to login</button>}</div>
 </form>;
}
