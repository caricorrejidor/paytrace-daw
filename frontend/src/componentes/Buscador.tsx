interface Props {
  texto: string;
  cargando: boolean;
  error: string | null;
  onCambiar: (texto: string) => void;
  onBuscar: (id: string) => void;
}

export function Buscador({ texto, cargando, error, onCambiar, onBuscar }: Props) {
  return (
    <form
      className="buscador"
      onSubmit={(evento) => {
        evento.preventDefault();
        if (!cargando) onBuscar(texto);
      }}
    >
      <label htmlFor="id-buscado">ID de la operación</label>
      <input
        id="id-buscado"
        type="text"
        value={texto}
        onChange={(evento) => onCambiar(evento.target.value)}
        maxLength={20}
        autoComplete="off"
        autoCapitalize="characters"
        spellCheck={false}
        aria-invalid={error !== null}
        aria-describedby={error === null ? "ayuda-id" : "error-id"}
      />
      {/* aria-disabled, y no disabled, para no perder el foco del teclado. */}
      <button type="submit" aria-disabled={cargando}>
        Buscar
      </button>
      {error === null ? (
        <p id="ayuda-id" className="secundario">
          Por ejemplo, OP-0001
        </p>
      ) : (
        <p id="error-id" role="alert" className="error">
          {error}
        </p>
      )}
    </form>
  );
}
