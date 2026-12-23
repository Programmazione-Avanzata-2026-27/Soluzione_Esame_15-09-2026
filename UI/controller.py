import flet as ft

class Controller:
    def __init__(self, view, model):
        self._view = view
        self._model = model

    def handle_creaGrafo(self, e):
        # n_voli: intero maggiore di 0
        try:
            n_voli = int(self._view.txtNumVoliMinimo.value)
        except ValueError:
            self._view.show_alert("Inserire un numero intero per il numero minimo di voli")
            return
        if n_voli <= 0:
            self._view.show_alert("Il numero minimo di voli deve essere maggiore di 0")
            return

        graph = self._model.build_graph(n_voli)

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(
            ft.Text(f"Grafo creato: {graph.number_of_nodes()} nodi (Stati), {graph.number_of_edges()} archi")
        )

        # Riempio la casella a discesa (prima la svuoto, altrimenti ad ogni click si aggiungono duplicati)
        self._view.ddStatoPartenza.options.clear()
        self._view.ddStatoPartenza.value = None
        for s in self._model._states:
            self._view.ddStatoPartenza.options.append(ft.dropdown.Option(s))

        # Abilito i controlli
        self._view.ddStatoPartenza.disabled = False
        self._view.btnStatiRaggiungibili.disabled = False
        self._view.txtNumStati.disabled = False
        self._view.btnCercaItinerario.disabled = False

        self._view.update_page()

    def handle_statiRaggiungibili(self, e):
        state = self._view.ddStatoPartenza.value
        if not state:
            self._view.show_alert("Selezionare uno Stato iniziale")
            return

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(ft.Text(f"Stati raggiungibili direttamente da {state}:"))
        i = 1
        for (s, n_flights) in self._model.get_reachable_states(state):
            self._view.txt_result.controls.append(ft.Text(f"{i}) {s} - voli: {n_flights}"))
            i += 1
        self._view.update_page()

    def handle_cercaItinerario(self, e):
        state = self._view.ddStatoPartenza.value
        if not state:
            self._view.show_alert("Selezionare uno Stato iniziale")
            return

        # K: intero tra 3 e 6, non maggiore del numero di nodi del grafo
        try:
            k = int(self._view.txtNumStati.value)
        except ValueError:
            self._view.show_alert("Inserire un numero intero per il numero di Stati da visitare")
            return
        n_nodes = self._model._graph.number_of_nodes()
        if k < 3 or k > 6 or k > n_nodes:
            self._view.show_alert(f"Il numero di Stati deve essere compreso tra 3 e 6 e non maggiore di {n_nodes}")
            return

        path, total = self._model.find_best_itinerary(state, k)

        self._view.txt_result.controls.clear()
        if len(path) == 0:
            self._view.show_alert(f"Nessun itinerario circolare con {k} Stati partendo da {state}")
            self._view.update_page()
            return

        self._view.txt_result.controls.append(ft.Text(f"Itinerario circolare ottimo da {state} con {k} Stati:"))
        i = 1
        for j in range(len(path) - 1):
            w = self._model.get_edge_weight(path[j], path[j + 1])
            self._view.txt_result.controls.append(ft.Text(f"{i}) {path[j]} -> {path[j + 1]} (voli: {w})"))
            i += 1
        w = self._model.get_edge_weight(path[-1], path[0])
        self._view.txt_result.controls.append(ft.Text(f"{i}) {path[-1]} -> {path[0]} (ritorno, voli: {w})"))
        self._view.txt_result.controls.append(ft.Text(f"Punteggio complessivo: {total}"))
        self._view.update_page()
