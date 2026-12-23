import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        self._graph = nx.DiGraph()
        self._states = []

        self._best_path = []
        self._best_weight = -1

    def build_graph(self, min_flights):
        self._graph.clear()

        self._states = DAO.get_states_with_min_flights(min_flights)
        self._graph.add_nodes_from(self._states)

        for (state1, state2, n_flights) in DAO.get_edges():
            # La query restituisce le coppie di tutti gli Stati: tengo solo quelle tra i nodi del grafo
            if state1 in self._graph and state2 in self._graph:
                self._graph.add_edge(state1, state2, weight=n_flights)
        return self._graph

    # VARIANTE CON QUERY SEMPLICE (facoltativa): al posto di build_graph, con DAO.get_flights_states
    # (vedi database/dao.py). Il peso e' un contatore: +1 per ogni volo trovato.
    # def build_graph(self, min_flights):
    #     self._graph.clear()
    #
    #     self._states = DAO.get_states_with_min_flights(min_flights)
    #     self._graph.add_nodes_from(self._states)
    #
    #     for (state1, state2) in DAO.get_flights_states():
    #         # Escludo i voli interni a uno Stato e quelli con Stati che non sono nodi
    #         if state1 != state2 and state1 in self._graph and state2 in self._graph:
    #             if self._graph.has_edge(state1, state2):
    #                 self._graph[state1][state2]["weight"] += 1  # un altro volo sullo stesso arco
    #             else:
    #                 self._graph.add_edge(state1, state2, weight=1)  # primo volo: creo l'arco
    #     return self._graph

    def get_reachable_states(self, state):
        result = []
        for s in self._graph.neighbors(state):
            result.append((s, self._graph[state][s]["weight"]))
        result.sort(key=lambda x: x[1], reverse=True)  # ordine decrescente di numero di voli
        return result

    def get_edge_weight(self, state1, state2):
        return self._graph[state1][state2]["weight"]

    def find_best_itinerary(self, start, k):
        self._best_path = []
        self._best_weight = -1

        self._recursion([start], 0, k)

        return self._best_path, self._best_weight

    def _recursion(self, partial, weight, k):
        last = partial[-1]

        # Condizione terminale: ho visitato k Stati, devo tornare direttamente allo Stato iniziale
        if len(partial) == k:
            if partial[0] in self._graph.neighbors(partial[-1]):
                total = weight + self._graph[last][partial[0]]["weight"]
                if total > self._best_weight:
                    self._best_weight = total
                    self._best_path = list(partial)  # copia: partial continuerà a cambiare
            return

        # Altrimenti provo ogni Stato raggiungibile da quello corrente e non ancora visitato
        for s in self._graph.neighbors(last):
            if s not in partial:
                partial.append(s)
                self._recursion(partial, weight + self._graph[last][s]["weight"], k)
                partial.pop()  # backtracking
