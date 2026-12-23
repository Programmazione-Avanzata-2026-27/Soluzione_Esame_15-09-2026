from database.DB_connect import DBConnect
from model.airport import Airport

class DAO:
    def __init__(self):
        pass

    @staticmethod
    def get_all_airports():
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)
        query = """SELECT * from airports a order by a.AIRPORT asc"""

        cursor.execute(query)

        for row in cursor:
            result.append(Airport(**row))

        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_states_with_min_flights(min_flights):
        """Gli Stati da cui sono partiti almeno min_flights voli: sono i nodi del grafo"""
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT a.STATE AS state, COUNT(*) AS n_flights
                FROM flights f, airports a
                WHERE f.ORIGIN_AIRPORT_ID = a.ID
                GROUP BY a.STATE
                HAVING COUNT(*) >= %s
                ORDER BY a.STATE
                """
        cursor.execute(query, (min_flights,))
        for row in cursor:
            result.append(row['state'])
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_edges():
        """Per ogni coppia ordinata di Stati diversi (S1, S2), il numero di voli da S1 a S2"""
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT a1.STATE AS state1, a2.STATE AS state2, COUNT(*) AS n_flights
                FROM flights f, airports a1, airports a2
                WHERE f.ORIGIN_AIRPORT_ID = a1.ID
                AND f.DESTINATION_AIRPORT_ID = a2.ID
                AND a1.STATE <> a2.STATE
                GROUP BY a1.STATE, a2.STATE
                """
        cursor.execute(query)
        for row in cursor:
            result.append((row['state1'], row['state2'], row['n_flights']))
        cursor.close()
        conn.close()
        return result

    # ---------------------------------------------------------------------------
    # VARIANTE CON QUERY SEMPLICE (facoltativa): una riga per ogni volo, i voli si contano in Python.
    # Per usarla: decommentare questo metodo e il build_graph alternativo in model/model.py,
    # e commentare get_edges e il build_graph attuale.
    # ---------------------------------------------------------------------------
    # @staticmethod
    # def get_flights_states():
    #     conn = DBConnect.get_connection()
    #     result = []
    #     cursor = conn.cursor(dictionary=True)
    #     query = """
    #             SELECT a1.STATE AS state1, a2.STATE AS state2
    #             FROM flights f, airports a1, airports a2
    #             WHERE f.ORIGIN_AIRPORT_ID = a1.ID
    #             AND f.DESTINATION_AIRPORT_ID = a2.ID
    #             """
    #     cursor.execute(query)
    #     for row in cursor:
    #         result.append((row['state1'], row['state2']))
    #     cursor.close()
    #     conn.close()
    #     return result
