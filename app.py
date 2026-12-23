"""Entry point for deploying the Dash app on Vercel."""
import visualization
 
visualization.initialize_app()
app = visualization.APP.server
 
