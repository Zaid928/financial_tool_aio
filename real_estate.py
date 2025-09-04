import streamlit as st

class RealEstateEstimator:
    def render(self):
        st.subheader("🏠 Real Estate Price Estimator")

        col1, col2 = st.columns(2)
        with col1:
            sqft = st.number_input("House Size (sqft)", min_value=200.0, step=50.0)
            bedrooms = st.number_input("Bedrooms", min_value=1, step=1)
            bathrooms = st.number_input("Bathrooms", min_value=1, step=1)
            balcony_size = st.number_input("Balcony Size (sqft)", min_value=0.0, step=10.0)
        with col2:
            property_type = st.selectbox("Property Type", ["Apartment", "Villa", "Independent House"])
            location_factor = st.slider("Location Multiplier (1.0 = average)", 0.5, 3.0, 1.0, 0.1)
            base_price_per_sqft = st.number_input("Base Price per sqft (₹)", min_value=1000.0, step=500.0, value=5000.0)

        if st.button("💰 Estimate Price"):
            estimated_price = (
                sqft * base_price_per_sqft +
                balcony_size * (base_price_per_sqft * 0.5) +
                bedrooms * 200000 +
                bathrooms * 150000
            ) * location_factor

            price_per_sqft = estimated_price / sqft

            st.success(f"🏷 Estimated Property Price: ₹{estimated_price:,.0f}")
            st.info(f"💵 Price per sqft: ₹{price_per_sqft:,.0f}")
