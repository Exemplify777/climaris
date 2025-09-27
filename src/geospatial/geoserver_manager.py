"""
GeoServer Manager for Spatial Data Publishing

This module provides functionality to manage GeoServer instances,
publish spatial data, and configure OGC services (WMS, WFS, WCS).
"""

import logging
import requests
import json
import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional, List, Tuple
import tempfile
import os
from datetime import datetime
import zipfile
import io

logger = logging.getLogger(__name__)


class GeoServerManager:
    """Manager for GeoServer operations"""
    
    def __init__(self, base_url: str, username: str = "admin", password: str = "geoserver", test_connection: bool = True):
        """
        Initialize GeoServer manager
        
        Args:
            base_url: GeoServer base URL (e.g., http://localhost:8080/geoserver)
            username: GeoServer admin username
            password: GeoServer admin password
            test_connection: Whether to test connection on initialization
        """
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.auth = (username, password)
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        # Test connection if requested
        if test_connection:
            self._test_connection()
    
    def _test_connection(self) -> bool:
        """
        Test connection to GeoServer
        
        Returns:
            True if connection successful
        """
        try:
            response = self.session.get(f"{self.base_url}/rest/about/status")
            response.raise_for_status()
            logger.info(f"Successfully connected to GeoServer at {self.base_url}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to GeoServer: {e}")
            raise ConnectionError(f"Cannot connect to GeoServer at {self.base_url}")
    
    def create_workspace(self, workspace_name: str, isolated: bool = False) -> bool:
        """
        Create a new workspace
        
        Args:
            workspace_name: Name of the workspace
            isolated: Whether the workspace is isolated
            
        Returns:
            True if workspace created successfully
        """
        workspace_data = {
            "workspace": {
                "name": workspace_name,
                "isolated": isolated
            }
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/rest/workspaces",
                data=json.dumps(workspace_data)
            )
            
            if response.status_code == 201:
                logger.info(f"Workspace '{workspace_name}' created successfully")
                return True
            elif response.status_code == 401:
                logger.error("Authentication failed")
                return False
            elif response.status_code == 409:
                logger.warning(f"Workspace '{workspace_name}' already exists")
                return True
            else:
                logger.error(f"Failed to create workspace: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating workspace: {e}")
            return False
    
    def create_datastore(self, workspace_name: str, datastore_name: str, 
                        db_host: str, db_port: int, db_name: str,
                        db_user: str, db_password: str) -> bool:
        """
        Create a PostGIS datastore
        
        Args:
            workspace_name: Name of the workspace
            datastore_name: Name of the datastore
            db_host: Database host
            db_port: Database port
            db_name: Database name
            db_user: Database username
            db_password: Database password
            
        Returns:
            True if datastore created successfully
        """
        datastore_data = {
            "dataStore": {
                "name": datastore_name,
                "type": "PostGIS",
                "enabled": True,
                "connectionParameters": {
                    "entry": [
                        {"@key": "host", "$": db_host},
                        {"@key": "port", "$": str(db_port)},
                        {"@key": "database", "$": db_name},
                        {"@key": "user", "$": db_user},
                        {"@key": "passwd", "$": db_password},
                        {"@key": "dbtype", "$": "postgis"},
                        {"@key": "schema", "$": "public"}
                    ]
                }
            }
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/rest/workspaces/{workspace_name}/datastores",
                data=json.dumps(datastore_data)
            )
            
            if response.status_code == 201:
                logger.info(f"Datastore '{datastore_name}' created successfully")
                return True
            elif response.status_code == 409:
                logger.warning(f"Datastore '{datastore_name}' already exists")
                return True
            else:
                logger.error(f"Failed to create datastore: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating datastore: {e}")
            return False
    
    def publish_featuretype(self, workspace_name: str, datastore_name: str,
                           table_name: str, featuretype_name: str = None) -> bool:
        """
        Publish a feature type from a database table
        
        Args:
            workspace_name: Name of the workspace
            datastore_name: Name of the datastore
            table_name: Name of the database table
            featuretype_name: Name for the feature type (defaults to table_name)
            
        Returns:
            True if feature type published successfully
        """
        if featuretype_name is None:
            featuretype_name = table_name
        
        featuretype_data = {
            "featureType": {
                "name": featuretype_name,
                "nativeName": table_name,
                "title": featuretype_name,
                "enabled": True,
                "srs": "EPSG:4326"
            }
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/rest/workspaces/{workspace_name}/datastores/{datastore_name}/featuretypes",
                data=json.dumps(featuretype_data)
            )
            
            if response.status_code == 201:
                logger.info(f"Feature type '{featuretype_name}' published successfully")
                return True
            elif response.status_code == 409:
                logger.warning(f"Feature type '{featuretype_name}' already exists")
                return True
            else:
                logger.error(f"Failed to publish feature type: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error publishing feature type: {e}")
            return False
    
    def publish_shapefile(self, workspace_name: str, datastore_name: str,
                         shapefile_path: str, layer_name: str = None) -> bool:
        """
        Publish a shapefile to GeoServer
        
        Args:
            workspace_name: Name of the workspace
            datastore_name: Name of the datastore
            shapefile_path: Path to the shapefile
            layer_name: Name for the layer (defaults to shapefile name)
            
        Returns:
            True if shapefile published successfully
        """
        if layer_name is None:
            layer_name = os.path.splitext(os.path.basename(shapefile_path))[0]
        
        # Create zip file with shapefile components
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            shapefile_dir = os.path.dirname(shapefile_path)
            shapefile_base = os.path.splitext(os.path.basename(shapefile_path))[0]
            
            # Add all shapefile components
            for ext in ['.shp', '.shx', '.dbf', '.prj', '.cpg']:
                file_path = os.path.join(shapefile_dir, shapefile_base + ext)
                if os.path.exists(file_path):
                    zip_file.write(file_path, os.path.basename(file_path))
        
        zip_buffer.seek(0)
        
        try:
            # Upload shapefile
            headers = {'Content-Type': 'application/zip'}
            response = self.session.put(
                f"{self.base_url}/rest/workspaces/{workspace_name}/datastores/{datastore_name}/file.shp",
                data=zip_buffer.getvalue(),
                headers=headers
            )
            
            if response.status_code == 201:
                logger.info(f"Shapefile '{shapefile_path}' published successfully")
                return True
            else:
                logger.error(f"Failed to publish shapefile: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error publishing shapefile: {e}")
            return False
    
    def create_style(self, style_name: str, sld_content: str) -> bool:
        """
        Create a new SLD style
        
        Args:
            style_name: Name of the style
            sld_content: SLD XML content
            
        Returns:
            True if style created successfully
        """
        headers = {'Content-Type': 'application/vnd.ogc.sld+xml'}
        
        try:
            response = self.session.post(
                f"{self.base_url}/rest/styles",
                data=sld_content,
                headers=headers,
                params={'name': style_name}
            )
            
            if response.status_code == 201:
                logger.info(f"Style '{style_name}' created successfully")
                return True
            elif response.status_code == 409:
                logger.warning(f"Style '{style_name}' already exists")
                return True
            else:
                logger.error(f"Failed to create style: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating style: {e}")
            return False
    
    def apply_style_to_layer(self, workspace_name: str, layer_name: str, 
                           style_name: str) -> bool:
        """
        Apply a style to a layer
        
        Args:
            workspace_name: Name of the workspace
            layer_name: Name of the layer
            style_name: Name of the style to apply
            
        Returns:
            True if style applied successfully
        """
        layer_data = {
            "layer": {
                "name": layer_name,
                "defaultStyle": {
                    "name": style_name
                }
            }
        }
        
        try:
            response = self.session.put(
                f"{self.base_url}/rest/layers/{workspace_name}:{layer_name}",
                data=json.dumps(layer_data)
            )
            
            if response.status_code == 200:
                logger.info(f"Style '{style_name}' applied to layer '{layer_name}'")
                return True
            else:
                logger.error(f"Failed to apply style: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error applying style: {e}")
            return False
    
    def get_layer_info(self, workspace_name: str, layer_name: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a layer
        
        Args:
            workspace_name: Name of the workspace
            layer_name: Name of the layer
            
        Returns:
            Layer information dictionary or None if not found
        """
        try:
            response = self.session.get(
                f"{self.base_url}/rest/layers/{workspace_name}:{layer_name}"
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get layer info: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting layer info: {e}")
            return None
    
    def get_layer_bounds(self, workspace_name: str, layer_name: str) -> Optional[Tuple[float, float, float, float]]:
        """
        Get the bounding box of a layer
        
        Args:
            workspace_name: Name of the workspace
            layer_name: Name of the layer
            
        Returns:
            Tuple of (minx, miny, maxx, maxy) or None if not found
        """
        layer_info = self.get_layer_info(workspace_name, layer_name)
        if layer_info and 'layer' in layer_info:
            bounds = layer_info['layer'].get('resource', {}).get('bbox', {})
            if bounds:
                return (
                    float(bounds.get('minx', 0)),
                    float(bounds.get('miny', 0)),
                    float(bounds.get('maxx', 0)),
                    float(bounds.get('maxy', 0))
                )
        return None
    
    def create_wms_layer(self, workspace_name: str, layer_name: str,
                        title: str = None, abstract: str = None) -> bool:
        """
        Create a WMS layer configuration
        
        Args:
            workspace_name: Name of the workspace
            layer_name: Name of the layer
            title: Layer title
            abstract: Layer abstract
            
        Returns:
            True if WMS layer created successfully
        """
        if title is None:
            title = layer_name
        
        wms_data = {
            "wmsLayer": {
                "name": layer_name,
                "title": title,
                "abstract": abstract or f"WMS layer for {layer_name}",
                "enabled": True,
                "advertised": True
            }
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/rest/workspaces/{workspace_name}/wmslayers",
                data=json.dumps(wms_data)
            )
            
            if response.status_code == 201:
                logger.info(f"WMS layer '{layer_name}' created successfully")
                return True
            else:
                logger.error(f"Failed to create WMS layer: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating WMS layer: {e}")
            return False
    
    def get_wms_capabilities(self, workspace_name: str = None) -> Optional[str]:
        """
        Get WMS capabilities document
        
        Args:
            workspace_name: Optional workspace name to filter
            
        Returns:
            WMS capabilities XML or None if failed
        """
        url = f"{self.base_url}/wms"
        if workspace_name:
            url += f"/{workspace_name}"
        url += "?service=WMS&version=1.3.0&request=GetCapabilities"
        
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return response.text
            else:
                logger.error(f"Failed to get WMS capabilities: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting WMS capabilities: {e}")
            return None
    
    def get_wfs_capabilities(self, workspace_name: str = None) -> Optional[str]:
        """
        Get WFS capabilities document
        
        Args:
            workspace_name: Optional workspace name to filter
            
        Returns:
            WFS capabilities XML or None if failed
        """
        url = f"{self.base_url}/wfs"
        if workspace_name:
            url += f"/{workspace_name}"
        url += "?service=WFS&version=2.0.0&request=GetCapabilities"
        
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return response.text
            else:
                logger.error(f"Failed to get WFS capabilities: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting WFS capabilities: {e}")
            return None
    
    def delete_layer(self, workspace_name: str, layer_name: str, 
                    recurse: bool = True) -> bool:
        """
        Delete a layer
        
        Args:
            workspace_name: Name of the workspace
            layer_name: Name of the layer
            recurse: Whether to delete recursively
            
        Returns:
            True if layer deleted successfully
        """
        try:
            response = self.session.delete(
                f"{self.base_url}/rest/layers/{workspace_name}:{layer_name}",
                params={'recurse': str(recurse).lower()}
            )
            
            if response.status_code == 200:
                logger.info(f"Layer '{layer_name}' deleted successfully")
                return True
            elif response.status_code == 404:
                logger.warning(f"Layer '{layer_name}' not found")
                return True
            else:
                logger.error(f"Failed to delete layer: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error deleting layer: {e}")
            return False
    
    def delete_workspace(self, workspace_name: str, recurse: bool = True) -> bool:
        """
        Delete a workspace
        
        Args:
            workspace_name: Name of the workspace
            recurse: Whether to delete recursively
            
        Returns:
            True if workspace deleted successfully
        """
        try:
            response = self.session.delete(
                f"{self.base_url}/rest/workspaces/{workspace_name}",
                params={'recurse': str(recurse).lower()}
            )
            
            if response.status_code == 200:
                logger.info(f"Workspace '{workspace_name}' deleted successfully")
                return True
            elif response.status_code == 404:
                logger.warning(f"Workspace '{workspace_name}' not found")
                return True
            else:
                logger.error(f"Failed to delete workspace: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error deleting workspace: {e}")
            return False
    
    def get_workspace_list(self) -> List[str]:
        """
        Get list of workspaces
        
        Returns:
            List of workspace names
        """
        try:
            response = self.session.get(f"{self.base_url}/rest/workspaces")
            
            if response.status_code == 200:
                data = response.json()
                workspaces = data.get('workspaces', {}).get('workspace', [])
                return [ws['name'] for ws in workspaces]
            else:
                logger.error(f"Failed to get workspace list: {response.text}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting workspace list: {e}")
            return []
    
    def get_layer_list(self, workspace_name: str = None) -> List[str]:
        """
        Get list of layers
        
        Args:
            workspace_name: Optional workspace name to filter
            
        Returns:
            List of layer names
        """
        try:
            url = f"{self.base_url}/rest/layers"
            if workspace_name:
                url = f"{self.base_url}/rest/workspaces/{workspace_name}/layers"
            
            response = self.session.get(url)
            
            if response.status_code == 200:
                data = response.json()
                layers = data.get('layers', {}).get('layer', [])
                return [layer['name'] for layer in layers]
            else:
                logger.error(f"Failed to get layer list: {response.text}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting layer list: {e}")
            return []
    
    def create_climate_risk_style(self) -> str:
        """
        Create a style for climate risk visualization
        
        Returns:
            SLD content for climate risk styling
        """
        sld_content = """<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0" 
    xmlns="http://www.opengis.net/sld" 
    xmlns:ogc="http://www.opengis.net/ogc"
    xmlns:xlink="http://www.w3.org/1999/xlink" 
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">
    <NamedLayer>
        <Name>climate_risk_style</Name>
        <UserStyle>
            <Title>Climate Risk Visualization</Title>
            <FeatureTypeStyle>
                <Rule>
                    <Name>Low Risk</Name>
                    <ogc:Filter>
                        <ogc:PropertyIsLessThan>
                            <ogc:PropertyName>risk_score</ogc:PropertyName>
                            <ogc:Literal>0.3</ogc:Literal>
                        </ogc:PropertyIsLessThan>
                    </ogc:Filter>
                    <PointSymbolizer>
                        <Graphic>
                            <Mark>
                                <WellKnownName>circle</WellKnownName>
                                <Fill>
                                    <CssParameter name="fill">#00ff00</CssParameter>
                                    <CssParameter name="fill-opacity">0.7</CssParameter>
                                </Fill>
                                <Stroke>
                                    <CssParameter name="stroke">#000000</CssParameter>
                                    <CssParameter name="stroke-width">1</CssParameter>
                                </Stroke>
                            </Mark>
                            <Size>8</Size>
                        </Graphic>
                    </PointSymbolizer>
                </Rule>
                <Rule>
                    <Name>Medium Risk</Name>
                    <ogc:Filter>
                        <ogc:And>
                            <ogc:PropertyIsGreaterThanOrEqualTo>
                                <ogc:PropertyName>risk_score</ogc:PropertyName>
                                <ogc:Literal>0.3</ogc:Literal>
                            </ogc:PropertyIsGreaterThanOrEqualTo>
                            <ogc:PropertyIsLessThan>
                                <ogc:PropertyName>risk_score</ogc:PropertyName>
                                <ogc:Literal>0.7</ogc:Literal>
                            </ogc:PropertyIsLessThan>
                        </ogc:And>
                    </ogc:Filter>
                    <PointSymbolizer>
                        <Graphic>
                            <Mark>
                                <WellKnownName>circle</WellKnownName>
                                <Fill>
                                    <CssParameter name="fill">#ffff00</CssParameter>
                                    <CssParameter name="fill-opacity">0.7</CssParameter>
                                </Fill>
                                <Stroke>
                                    <CssParameter name="stroke">#000000</CssParameter>
                                    <CssParameter name="stroke-width">1</CssParameter>
                                </Stroke>
                            </Mark>
                            <Size>10</Size>
                        </Graphic>
                    </PointSymbolizer>
                </Rule>
                <Rule>
                    <Name>High Risk</Name>
                    <ogc:Filter>
                        <ogc:PropertyIsGreaterThanOrEqualTo>
                            <ogc:PropertyName>risk_score</ogc:PropertyName>
                            <ogc:Literal>0.7</ogc:Literal>
                        </ogc:PropertyIsGreaterThanOrEqualTo>
                    </ogc:Filter>
                    <PointSymbolizer>
                        <Graphic>
                            <Mark>
                                <WellKnownName>circle</WellKnownName>
                                <Fill>
                                    <CssParameter name="fill">#ff0000</CssParameter>
                                    <CssParameter name="fill-opacity">0.7</CssParameter>
                                </Fill>
                                <Stroke>
                                    <CssParameter name="stroke">#000000</CssParameter>
                                    <CssParameter name="stroke-width">1</CssParameter>
                                </Stroke>
                            </Mark>
                            <Size>12</Size>
                        </Graphic>
                    </PointSymbolizer>
                </Rule>
            </FeatureTypeStyle>
        </UserStyle>
    </NamedLayer>
</StyledLayerDescriptor>"""
        
        return sld_content
    
    def setup_climaris_workspace(self, db_host: str, db_port: int, db_name: str,
                                db_user: str, db_password: str) -> bool:
        """
        Set up the complete Climaris workspace with datastore and layers
        
        Args:
            db_host: Database host
            db_port: Database port
            db_name: Database name
            db_user: Database username
            db_password: Database password
            
        Returns:
            True if setup completed successfully
        """
        workspace_name = "climaris"
        datastore_name = "climaris_postgis"
        
        try:
            # Create workspace
            if not self.create_workspace(workspace_name):
                return False
            
            # Create datastore
            if not self.create_datastore(workspace_name, datastore_name, 
                                       db_host, db_port, db_name, db_user, db_password):
                return False
            
            # Create climate risk style
            sld_content = self.create_climate_risk_style()
            if not self.create_style("climate_risk_style", sld_content):
                return False
            
            # Publish layers
            layers = [
                ("bronze_climate_data", "Bronze Climate Data"),
                ("silver_climate_measurements", "Silver Climate Measurements"),
                ("gold_climate_risk_indicators", "Gold Climate Risk Indicators")
            ]
            
            for table_name, layer_title in layers:
                if not self.publish_featuretype(workspace_name, datastore_name, table_name):
                    logger.warning(f"Failed to publish layer {table_name}")
                    continue
                
                # Apply climate risk style to risk indicators
                if table_name == "gold_climate_risk_indicators":
                    if not self.apply_style_to_layer(workspace_name, table_name, "climate_risk_style"):
                        logger.warning(f"Failed to apply style to {table_name}")
            
            logger.info("Climaris workspace setup completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error setting up Climaris workspace: {e}")
            return False
