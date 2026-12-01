import customtkinter as ctk
import pandas as pd
import constants

from tkinter import messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class HeatMapMaker(ctk.CTkFrame):
    def __init__(self, master, handler):
        super().__init__(master)
        # DataHandler
        self.handler = handler

        # Création de la figure.
        self.figure = Figure(figsize=(12, 6), dpi=100)
        self.ax = self.figure.add_subplot(111)

        # Barre de couleurs, initialement vide.
        self.colorbar = None

        # Intégration du graphique dans CustomTkinter.
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Message de départ.
        self.afficher_message("Chargez un fichier CSV")

    def create_heatmap(self, pivot_table, params):
        # Effacer ancien carte thermique.
        self.ax.clear()
        self.ax.axis("on")

        # Créer la carte thermique à partir des données.
        im = self.ax.imshow(pivot_table.values, cmap="YlOrRd", aspect="auto")

        # Définir les heures sur l'axe horizontal.
        self.ax.set_xticks(range(24))
        self.ax.set_xticklabels(range(24))

        # Définir les jours sur l'axe vertical
        self.ax.set_yticks(range(7), labels=constants.JOURNEES)

        # Ajouter les titres des axes.
        self.ax.set_xlabel("Heure")
        self.ax.set_ylabel("Jour")

        # Ajouter le titre du graphique.
        self.ax.set_title(f"{params[0]} par jour et par heure au mois de {params[1]} en {params[2]}")

        # Appeler la fonction pour créer la barre de couleurs.
        self.create_colorbar(im)

        # Actualiser le graphique.
        self.canvas.draw_idle()

    def create_colorbar(self, im):
        # Créer la barre de couleurs une seule fois.
        if self.colorbar is None:
            self.colorbar = self.figure.colorbar(
                im,
                ax=self.ax,
                orientation="horizontal"
            )
            self.colorbar.set_label("Fréquence des collisions")
        else:
            # Actualiser la barre de couleurs existante.
            self.colorbar.update_normal(im)

    def update_heatmap(self, annee, mois, type_victimes, texte_stats):
        # Si les données ne sont pas chargées, arrêter l'éxecution.
        if self.handler.df.empty:
            return

        # Prendre l'indice du mois.
        mois_index = constants.MOIS.index(mois) + 1

        # Copier le DataFrame.
        resultat = self.handler.df.copy()

        # Garder seulement les accidents de l'année sélectionnée
        resultat = resultat[resultat["AN"] == int(annee)]

        # Calculer le total pour l'année complète.
        if type_victimes == "Nombre de collisions":
            t_annee = len(resultat)
        else:
            t_annee = resultat[constants.TYPE_VICTIMES[type_victimes]].sum()

        self.total_annee = t_annee

        # Transformer la date de l'accident en datetime.
        # Ensuite filtrer le DataFrame par mois.
        resultat["DT_ACCDN"] = pd.to_datetime(resultat["DT_ACCDN"]) 
        resultat = resultat[resultat["DT_ACCDN"].dt.month == mois_index]

        # Extraire l'heure de chaque accident
        resultat["HEURE"] = pd.to_numeric(resultat["HEURE_ACCDN"].str[:2], errors="coerce")

        # Déterminer la valeur à utiliser selon le choix de l'utilisateur.
        if type_victimes == "Nombre de collisions":
            # Chaque ligne représente une collision.
            resultat["VALEUR"] = 1
        else:
            # Récupérer la colonne correspondant au type sélectionné.
            resultat["VALEUR"] = resultat[constants.TYPE_VICTIMES[type_victimes]]

        # Vérifier si le DataFrame est vide ou si toutes les valeurs sont égales à zéro.
        if resultat.empty or resultat["VALEUR"].sum() == 0:
            messagebox.showwarning(
                "Aucune donnée disponible",
                f"Aucune donnée n'a été trouvée pour « {type_victimes} » "
                f"durant le mois de {mois} {annee}.\n\n"
                "Veuillez sélectionner une autre période ou un autre type de données."
            )

        # Créer un tableau croisé dynamique.
        # Les lignes représentent les jours.
        # Les colonnes représentent les heures.
        # Les valeurs sont additionnées.

        df_pivot = resultat.pivot_table(
            index="JR_SEMN_ACCDN",
            columns="HEURE",
            values="VALEUR",
            aggfunc="sum",
            fill_value=0
        )

        # Liste des jours de la semaine dans l'ordre.
        jours = ["LU", "MA", "ME", "JE", "VE", "SA", "DI"]

        # S'assurer que les 7 jours et les 24 heures sont présents.
        df_pivot = df_pivot.reindex(index=jours, columns=range(24), fill_value=0)

        # Réinitialiser le graphique.
        self.create_heatmap(df_pivot, (type_victimes, mois, annee))
        self.update_texte_stats(texte_stats, df_pivot)

        # Préparer les données pour l'exportation CSV
        self.handler.df_resultats = df_pivot.reset_index()

        # Préparer le graphique pour l'exportation PNG.
        self.handler.graph_resultat = self.figure

    def update_texte_stats(self, texte_stats, pivot_table):
        # Calculer le total du mois.
        total_mois = pivot_table.values.sum()

        # Calculer le total pour chaque journée.
        total_jours = pivot_table.sum(axis=1)

        # Trouver la journée la plus chargée.
        jour_record = total_jours.idxmax()
        valeur_jour_record = total_jours.max()

        # Convertisseur pour le noms de journées. Ex. VE => Vendredi.
        conv_journee = {journee.upper()[:2]: journee for journee in constants.JOURNEES}

        # Calculer le total pour chaque heure.
        total_heures = pivot_table.sum(axis=0)

        # Trouver l'heure de pointe.
        heure_record = total_heures.idxmax()
        valeur_heure_record = total_heures.max()

        # Trouver la combinaison jour/heure avec le plus de collisions.
        jour_rc, heure_rc = divmod(
            pivot_table.values.argmax(),
            pivot_table.shape[1]
        )

        valeur_record = pivot_table.values.max()

        # Nouveau texte de statistiques.
        texte = (f"Total du mois: {total_mois}\n\n"
                f"Total de l'année: {self.total_annee}\n\n"
                f"Journée la plus chargée: {conv_journee[jour_record]} ({valeur_jour_record})\n\n"
                f"Heure la plus chargée: {heure_record}h00 ({valeur_heure_record})\n\n"
                f"Jour et heure record: {constants.JOURNEES[jour_rc]} à {heure_rc}h00 ({valeur_record})\n\n")
                
        # Changer le texte de statistiques.
        texte_stats.configure(text=texte)

    def afficher_message(self, message):
        # Effacer l'ancien graphique.
        self.ax.clear()

        # Si la barre de couleurs est visible, l'effacer.
        if self.colorbar is not None:
            self.colorbar.remove()
            self.colorbar = None

        # Créer le texte au millieu du graphique.
        self.ax.text(
            0.5,
            0.5,
            message,
            fontsize=16,
            ha='center',
            va='center', 
            transform=self.ax.transAxes
        )

        # Cacher le graphique vide.
        self.ax.axis("off")