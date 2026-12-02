import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { login } from '../../services/api';

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  async function submit(event) {
    event.preventDefault();
    setError('');
    setBusy(true);
    try {
      onLogin(await login(username, password));
      navigate(location.state?.next || '/store', { replace: true });
    } catch (failure) {
      setError(failure.response?.status === 401 ? 'Datos de ingreso incorrectos.' : 'No se pudo iniciar sesión.');
    } finally {
      setBusy(false);
    }
  }
  return <><h1>Ingresar a la tienda</h1>
    {error && <p role="alert">{error}</p>}
    <form onSubmit={submit}>
      <label>Usuario <input autoComplete="username" required value={username} onChange={(event) => setUsername(event.target.value)} /></label>
      <label>Contraseña <input type="password" autoComplete="current-password" required value={password} onChange={(event) => setPassword(event.target.value)} /></label>
      <button disabled={busy}>Ingresar</button>
    </form></>;
}
