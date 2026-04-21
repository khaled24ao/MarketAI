"""API Documentation using Swagger/OpenAPI."""

SWAGGER_INFO = {
    "openapi": "3.0.0",
    "info": {
        "title": "MarketAI API",
        "description": "AI-powered stock market analysis platform",
        "version": "1.0.0",
        "contact": {
            "name": "MarketAI Team",
            "email": "api@marketai.com",
        },
        "license": {
            "name": "MIT",
        },
    },
    "servers": [
        {
            "url": "http://localhost:5000",
            "description": "Development server",
        },
    ],
    "tags": [
        {"name": "stocks", "description": "Stock data operations"},
        {"name": "analyze", "description": "AI analysis operations"},
    ],
    "paths": {
        "/api/v1/stock/{symbol}": {
            "get": {
                "tags": ["stocks"],
                "summary": "Get stock data",
                "description": "Retrieve comprehensive stock data for a given symbol",
                "operationId": "get_stock",
                "parameters": [
                    {
                        "name": "symbol",
                        "in": "path",
                        "description": "Stock symbol (e.g., AAPL, GOOGL)",
                        "required": True,
                        "schema": {"type": "string", "example": "AAPL"},
                        "style": "simple",
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Successful response",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/StockData"}
                            }
                        }
                    },
                    "400": {"$ref": "#/components/responses/BadRequest"},
                    "404": {"$ref": "#/components/responses/NotFound"},
                },
            }
        },
        "/api/v1/stock/{symbol}/history": {
            "get": {
                "tags": ["stocks"],
                "summary": "Get price history",
                "description": "Retrieve historical price data for charting",
                "operationId": "get_history",
                "parameters": [
                    {
                        "name": "symbol",
                        "in": "path",
                        "description": "Stock symbol",
                        "required": True,
                        "schema": {"type": "string"},
                    },
                    {
                        "name": "period",
                        "in": "query",
                        "description": "Time period (1d, 5d, 1mo, 3mo, 6mo, 1y)",
                        "schema": {"type": "string", "default": "1mo"},
                        "enum": ["1d", "5d", "1mo", "3mo", "6mo", "1y"],
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Successful response",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/PriceHistory"}
                            }
                        }
                    }
                }
            }
        },
        "/api/v1/stock/compare": {
            "get": {
                "tags": ["stocks"],
                "summary": "Compare stocks",
                "description": "Compare multiple stocks side by side",
                "operationId": "compare",
                "parameters": [
                    {
                        "name": "symbols",
                        "in": "query",
                        "description": "Comma-separated symbols",
                        "schema": {"type": "string", "example": "AAPL,GOOGL,MSFT"},
                    }
                ],
                "responses": {
                    "200": {"description": "Successful response"},
                }
            }
        },
        "/api/v1/analyze": {
            "post": {
                "tags": ["analyze"],
                "summary": "Run AI analysis",
                "description": "Perform comprehensive AI-powered analysis on a stock",
                "operationId": "analyze_stock",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/AnalyzeRequest"},
                            "example": {"symbol": "AAPL"}
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Successful response",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/Analysis"}
                            }
                        }
                    }
                }
            }
        },
        "/api/v1/analyze/health": {
            "get": {
                "tags": ["analyze"],
                "summary": "Health check",
                "description": "Check API health status",
                "responses": {
                    "200": {
                        "description": "Healthy",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/HealthStatus"}
                            }
                        }
                    }
                }
            }
        },
    },
    "components": {
        "schemas": {
            "StockData": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string"},
                    "company_name": {"type": "string"},
                    "current_price": {"type": "number"},
                    "change": {"type": "number"},
                    "change_percent": {"type": "number"},
                    "volume": {"type": "integer"},
                    "market_cap": {"type": "integer"},
                    "pe_ratio": {"type": "number"},
                    "eps": {"type": "number"},
                    "fifty_two_week_high": {"type": "number"},
                    "fifty_two_week_low": {"type": "number"},
                }
            },
            "PriceHistory": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string"},
                    "period": {"type": "string"},
                    "data": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "date": {"type": "string"},
                                "open": {"type": "number"},
                                "high": {"type": "number"},
                                "low": {"type": "number"},
                                "close": {"type": "number"},
                                "volume": {"type": "integer"},
                            }
                        }
                    }
                }
            },
            "AnalyzeRequest": {
                "type": "object",
                "required": ["symbol"],
                "properties": {
                    "symbol": {"type": "string"}
                }
            },
            "Analysis": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string"},
                    "stock_data": {"$ref": "#/components/schemas/StockData"},
                    "ai_analysis": {"type": "object"},
                    "news": {"type": "array"},
                    "price_history": {"type": "array"},
                }
            },
            "HealthStatus": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "enum": ["ok"]},
                    "groq": {"type": "boolean"},
                    "market": {"type": "boolean"},
                    "news": {"type": "boolean"},
                }
            }
        },
        "responses": {
            "BadRequest": {
                "description": "Bad request",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "success": {"type": "boolean"},
                                "message": {"type": "string"}
                            }
                        }
                    }
                }
            },
            "NotFound": {
                "description": "Not found",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "success": {"type": "boolean"},
                                "message": {"type": "string"}
                            }
                        }
                    }
                }
            }
        }
    }
}