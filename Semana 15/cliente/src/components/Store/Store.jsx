import React, { useEffect, useState } from 'react';
import { Link, Navigate, Route, Routes } from 'react-router-dom';
import Catalog from '../Catalog/Catalog';
import ProductForm from '../ProductForm/ProductForm';
import ProductDetail from '../ProductDetail/ProductDetail';
import Login from '../Login/Login';
import Cart from '../Cart/Cart';
import Orders from '../Orders/Orders';
import { getSession, logout } from '../../services/api';
import '../../styles/store.css';

export default function Store() {
  const [identity, setIdentity] = useState(() => getSession()?.user || null);
  const [lines, setLines] = useState(() => JSON.parse(localStorage.getItem('store-cart') || '[]'));
  useEffect(() => {
    localStorage.setItem('store-cart', JSON.stringify(lines));
  }, [lines]);

  useEffect(() => {
    function syncIdentity() { setIdentity(getSession()?.user || null); }
    window.addEventListener('hashchange', syncIdentity);
    return () => window.removeEventListener('hashchange', syncIdentity);
  }, []);

  function add(product) {
    setLines((current) => current.some((line) => line.id === product.id)
      ? current.map((line) => line.id === product.id
        ? { ...line, quantity: Math.min(999, line.quantity + 1) } : line)
      : [...current, { id: product.id, name: product.name, price: product.price, quantity: 1 }]);
  }

  function changeQuantity(id, quantity) {
    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 999) return;
    setLines((current) => current.map((line) => line.id === id ? { ...line, quantity } : line));
  }

  function signOut() {
    logout();
    setIdentity(null);
  }

  return <div className="store"><nav><Link to="/store">Catálogo</Link>
    <Link to="/cart">Carrito ({lines.reduce((total, line) => total + line.quantity, 0)})</Link>
    <Link to="/orders">Mis pedidos</Link>
    {identity ? <><span>{identity.username}</span><button onClick={signOut}>Salir</button></>
      : <Link to="/login">Ingresar</Link>}</nav>
    <main><Routes>
      <Route path="/store" element={<Catalog canManage={Boolean(identity?.is_staff)} />} />
      <Route path="/products/new" element={identity?.is_staff ? <ProductForm /> : <Navigate to="/store" replace />} />
      <Route path="/products/:id/edit" element={identity?.is_staff ? <ProductForm editing /> : <Navigate to="/store" replace />} />
      <Route path="/products/:id" element={<ProductDetail add={add} />} />
      <Route path="/login" element={<Login onLogin={(session) => setIdentity(session.user)} />} />
      <Route path="/cart" element={<Cart lines={lines} identity={identity} changeQuantity={changeQuantity}
        remove={(id) => setLines((current) => current.filter((line) => line.id !== id))}
        clear={() => setLines([])} />} />
      <Route path="/orders" element={identity ? <Orders /> : <Navigate to="/login" state={{ next: '/orders' }} replace />} />
    </Routes></main></div>;
}
