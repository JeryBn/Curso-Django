import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { orders } from '../../services/api';

export default function Cart({ lines, changeQuantity, remove, clear, identity }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  const total = lines.reduce((sum, line) => sum + Math.round(Number(line.price) * 100) * line.quantity, 0);
  async function checkout() {
    if (!identity) {
      navigate('/login', { state: { next: '/cart' } });
      return;
    }
    setBusy(true);
    setError('');
    try {
      const order = await orders.create(lines.map((line) => ({
        product: line.id, quantity: line.quantity,
      })));
      clear();
      navigate('/orders', { state: { created: order.id } });
    } catch (failure) {
      setError(failure.response?.data?.items?.[0] || 'No se pudo crear el pedido.');
    } finally {
      setBusy(false);
    }
  }
  return <><h1>Carrito</h1>
    {!lines.length && <p>El carrito está vacío. <Link to="/store">Ver catálogo</Link></p>}
    {lines.map((line) => <article key={line.id}>
      <h2>{line.name}</h2><p>S/ {line.price} por unidad</p>
      <label>Cantidad <input type="number" min="1" max="999" value={line.quantity}
        disabled={busy} onChange={(event) => changeQuantity(line.id, Number(event.target.value))} /></label>
      <button disabled={busy} onClick={() => remove(line.id)}>Quitar</button>
    </article>)}
    <p>Total provisional <strong>S/ {(total / 100).toFixed(2)}</strong></p>
    {error && <p role="alert">{error}</p>}
    <button disabled={busy || !lines.length} onClick={checkout}>Confirmar pedido</button>
  </>;
}
