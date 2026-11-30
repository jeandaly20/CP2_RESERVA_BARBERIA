from app import create_app

app = create_app()  # usa la variable de entorno APP_VARIANT (basica | premium)

if __name__ == "__main__":
    app.run(debug=True)
