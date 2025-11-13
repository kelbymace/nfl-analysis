"""
Created 11/13/2025

@author: Kelby Mace

"""

import numpy as np
import pandas as pd
import os


class Team:
    """Class representing an NFL team. """
    def __init__(self, name, location):
        self.name = name
        self.location = location
        self.record_df = None


class Season:
    """Class representing an NFL season."""
    def __init__(self, year):
        self.year = year
        self.games = []

    def add_game(self, game):
        self.games.append(game)