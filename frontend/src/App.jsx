import React,{useEffect,useState} from "react";
import api from "./api";
import Auth from "./Auth";

export default function App(){
 const [logged,setLogged]=useState(!!localStorage.getItem("access"));
 const [products,setProducts]=useState([]),[search,setSearch]=useState(""),[cart,setCart]=useState(null),[role,setRole]=useState("customer");
 const [categories,setCategories]=useState([]),[message,setMessage]=useState("");
 async function load(){try{const [p,c]=await Promise.all([api.get("/products/"),api.get("/categories/")]);setProducts(p.data);setCategories(c.data);if(logged){try{const r=await api.get("/cart/");setCart(r.data)}catch{} }}catch(e){setMessage("Cannot connect to API. Start Django backend first.");}}
 useEffect(()=>{load()},[logged]);
 async function add(product){try{const r=await api.post("/cart/items/",{product:product.id,quantity:1});setCart(r.data);setMessage(`${product.product_name} added to cart`)}catch(e){setMessage(e.response?.data?.detail||"Please login to add products")}}
 async function logout(){localStorage.clear();setLogged(false);setCart(null)}
 const shown=products.filter(p=>p.product_name.toLowerCase().includes(search.toLowerCase()));
 if(!logged)return <Auth onLogin={()=>setLogged(true)}/>;
 return <div className="app"><header><div className="brand">🥬 FreshMart</div><nav><a href="#shop">Shop</a><a href="#cart">Cart ({cart?.items?.length||0})</a><a href="#admin">Admin</a></nav><button className="outline" onClick={logout}>Logout</button></header>
 <section className="hero"><div><span className="eyebrow">FRESH • DAILY • DELIVERED</span><h1>Groceries made<br/>simple.</h1><p>Fresh essentials for your home, delivered with care.</p><a className="cta" href="#shop">Shop products</a></div><div className="hero-art">🥑 🥦 🍅 🍊</div></section>
 {message&&<p className="notice">{message}</p>}
 <main id="shop"><div className="section-head"><div><span className="eyebrow">OUR STORE</span><h2>Shop groceries</h2></div><input className="search" placeholder="Search products..." value={search} onChange={e=>setSearch(e.target.value)}/></div>
 <div className="products">{shown.map(p=><article className="product" key={p.id}><div className="product-image">{p.image_url?<img src={p.image_url} alt={p.product_name}/>:<span>🛒</span>}</div><div className="product-info"><small>{p.category_name||"Grocery"}</small><h3>{p.product_name}</h3><p>{p.unit} · Stock: {p.stock}</p><div className="price-row"><b>₹{p.retail_price}</b><button disabled={p.stock<1||p.is_expired} onClick={()=>add(p)}>Add</button></div></div></article>)}</div>
 <section className="cart" id="cart"><div><span className="eyebrow">YOUR BASKET</span><h2>Cart</h2></div>{cart?.items?.length?cart.items.map(i=><p key={i.id}>{i.product_name} × {i.quantity} — ₹{i.retail_price}</p>):<p>Your cart is empty. Add some groceries.</p>}</section>
 <section className="admin" id="admin"><span className="eyebrow">MANAGEMENT</span><h2>Admin & operations</h2><p>Manage staff, delivery accounts, products, stock, expiry dates, orders and reports from the secure Django admin panel.</p><a href="http://127.0.0.1:8000/admin/" target="_blank" rel="noreferrer">Open Django Admin ↗</a><p className="muted">Admin APIs are protected by role permissions. Create staff and delivery accounts using POST /api/users/.</p></section>
 </main><footer>FreshMart Grocery Management · Freshness you can trust</footer></div>;
}
