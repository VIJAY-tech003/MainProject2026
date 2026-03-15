from kivy.uix.screenmanager import ScreenManager, Screen
import uuid
from dbCon import getSentimentalReport
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy_garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
import matplotlib.pyplot as plt

class DashboardScreen(Screen):

    chart_widget = None

    # to create session id using uuid lybrary. it is called in chatHistoryLog()
    @staticmethod
    def sessionID():
        # Version 4 (random)
        unique_id = uuid.uuid4()
        print('session ID: ',unique_id)  # e.g., 'f47ac10b-58cc-4372-a567-0e02b2c3d479'
        with open('sessionID.txt','w') as f:
            f.write(str(unique_id))
        return str(unique_id)
    session_ID=sessionID()

    # to create new session id while clicking the new chat
    @classmethod
    def new_session_id(cls):
        cls.session_ID=cls.sessionID()
    
    # to log the report default
    def sentimentalReport(self):
        text=''
        with open('CurrentUser.txt')as f:
            user=f.read()
        data = getSentimentalReport(user)
        if data is None:
            return ''
        for item in data:
            text+=str(item[0])+'  -  '+str(item[1])+'\n'
        return text
    
    # to log the report if relogin
    def update_report(self):
        res = self.sentimentalReport()
        self.render_chart()
        self.ids.report_log.text = 'No data available' if not res else res 

    def on_enter(self):
        self.update_report()
        
    def render_chart(self):
        with open('CurrentUser.txt') as f:
            user = f.read()
        data = getSentimentalReport(user)
        
        container = self.ids.chart_container
        container.clear_widgets()

        if not data or len(data) == 0:
            return

        dates = []
        moods = []
        for x in data:
            dates.append(x[0])
            moods.append(float(x[1]))

        plt.clf()
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.plot(dates, moods, marker='o', color='#2196F3', linewidth=2)
        ax.axhline(0, color='gray', linestyle='--')
        
        ax.set_title('Sentiment Trend', color='white', fontsize=12)
        ax.set_xlabel('Date', color='white', fontsize=10)
        ax.set_ylabel('Sentiment Polarity', color='white', fontsize=10)
        ax.tick_params(colors='white')
        ax.set_ylim(-1.1, 1.1)

        # Better dark theme integration
        fig.patch.set_facecolor('#1E1E24')
        ax.set_facecolor('#1E1E24')
        
        # Prevent x-axis labels from overlapping
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
        plt.tight_layout()

        self.chart_widget = FigureCanvasKivyAgg(plt.gcf())
        container.add_widget(self.chart_widget)