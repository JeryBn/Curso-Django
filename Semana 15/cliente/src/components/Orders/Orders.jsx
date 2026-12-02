import React, { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { orders } from '../../services/api';

export default function Orders() {
  const [list, setList] = useState(null);
  const [error, setError] = useState('');
  const location = useLocation();
  useEffect(() => {
    orders.list().then(setList).catch(() => setError('No se pudieron cargar tus pedidos.'));
  }, []);
  return <><h1>Mis pedidos</h1>
    {location.state?.created && <p role="status">Pedido #{location.state.created} confirmado.</p>}
    {error && <p role="alert">{error}</p>}
    {!error && list === null && <p>Cargando pedidos…</p>}
    {list?.length === 0 && <p>Todavía no tienes pedidos.</p>}
    {list?.map((order) => <article key={order.id}><h2>Pedido #{order.id}</h2>
      <p>{order.status === 'pending' ? 'Pendiente' : order.status} · S/ {order.total}</p>
      <ul>{order.items.map((line) => <li key={line.product}>{line.quantity} × {line.product_name} · S/ {line.unit_price} por unidad</li>)}</ul>
    </article>)}
  </>;
}
