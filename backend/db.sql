-- Enhanced Fulfillment & Logistics Schema
USE EcommerceDB;

-- 1. Fulfillment Centers & Warehouses
CREATE TABLE Fulfillment_centers (
    center_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    center_code VARCHAR(50) UNIQUE NOT NULL,
    center_name VARCHAR(255) NOT NULL,
    center_type ENUM('warehouse', 'store', 'dropship', '3pl') DEFAULT 'warehouse',
    
    -- Contact Information
    contact_name VARCHAR(255),
    contact_email VARCHAR(255),
    contact_phone VARCHAR(30),
    
    -- Address
    address_line1 VARCHAR(255) NOT NULL,
    address_line2 VARCHAR(255),
    city VARCHAR(100) NOT NULL,
    state_province VARCHAR(100),
    postal_code VARCHAR(20),
    country_code CHAR(2) NOT NULL,
    
    -- Operational Details
    timezone VARCHAR(50) DEFAULT 'UTC',
    operating_hours JSON,
    processing_capacity INT, -- orders per day
    is_active BOOLEAN DEFAULT TRUE,
    is_primary BOOLEAN DEFAULT FALSE,
    
    -- Shipping Capabilities
    supported_carriers JSON, -- Array of carrier codes
    packaging_types JSON, -- Available packaging options
    max_weight_kg DECIMAL(8,3),
    max_dimensions VARCHAR(100),
    
    -- Service Level Agreements
    same_day_cutoff_time TIME,
    next_day_cutoff_time TIME,
    processing_time_hours INT DEFAULT 24,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_center_active (is_active),
    INDEX idx_center_country (country_code)
);

-- 2. Shipping Carriers & Services
CREATE TABLE Shipping_carriers (
    carrier_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    carrier_code VARCHAR(50) UNIQUE NOT NULL, -- 'ups', 'fedex', 'usps'
    carrier_name VARCHAR(255) NOT NULL,
    carrier_type ENUM('parcel', 'freight', 'ltl', 'white_glove') DEFAULT 'parcel',
    website VARCHAR(500),
    customer_service_phone VARCHAR(30),
    is_active BOOLEAN DEFAULT TRUE,
    supports_tracking BOOLEAN DEFAULT TRUE,
    supports_insurance BOOLEAN DEFAULT TRUE,
    integration_type ENUM('api', 'manual', 'third_party') DEFAULT 'manual',
    api_credentials JSON, -- Encrypted storage for API keys
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_carrier_active (is_active)
);

CREATE TABLE Shipping_services (
    service_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    carrier_id BINARY(16) NOT NULL,
    service_code VARCHAR(50) NOT NULL, -- 'ground', '2day', 'overnight'
    service_name VARCHAR(255) NOT NULL,
    service_description TEXT,
    
    -- Delivery Specifications
    estimated_days_min INT,
    estimated_days_max INT,
    is_expedited BOOLEAN DEFAULT FALSE,
    is_international BOOLEAN DEFAULT FALSE,
    
    -- Package Constraints
    max_weight_kg DECIMAL(8,3),
    max_length_cm DECIMAL(8,2),
    max_width_cm DECIMAL(8,2),
    max_height_cm DECIMAL(8,2),
    
    -- Special Handling
    requires_signature BOOLEAN DEFAULT FALSE,
    is_insured BOOLEAN DEFAULT FALSE,
    has_delivery_confirmation BOOLEAN DEFAULT TRUE,
    
    is_active BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (carrier_id) REFERENCES Shipping_carriers(carrier_id),
    UNIQUE KEY unique_carrier_service (carrier_id, service_code),
    INDEX idx_service_active (is_active)
);

-- 3. Shipping Zones & Rates
CREATE TABLE Shipping_zones (
    zone_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    zone_name VARCHAR(255) NOT NULL,
    zone_description TEXT,
    country_codes JSON, -- Array of country codes
    postal_code_ranges JSON, -- Array of postal code patterns
    is_active BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_zone_active (is_active)
);

CREATE TABLE Shipping_rates (
    rate_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    zone_id BINARY(16) NOT NULL,
    carrier_id BINARY(16) NOT NULL,
    service_id BINARY(16) NOT NULL,
    fulfillment_center_id BINARY(16) NOT NULL,
    
    -- Rate Calculation
    rate_type ENUM('flat', 'weight_based', 'price_based', 'item_based') DEFAULT 'flat',
    base_rate DECIMAL(12,2) NOT NULL,
    per_kg_rate DECIMAL(12,2) DEFAULT 0,
    per_item_rate DECIMAL(12,2) DEFAULT 0,
    free_shipping_threshold DECIMAL(12,2),
    
    -- Handling Fees
    handling_fee DECIMAL(12,2) DEFAULT 0,
    insurance_rate DECIMAL(5,4) DEFAULT 0, -- percentage of order value
    
    -- Minimum/Maximum Charges
    minimum_charge DECIMAL(12,2),
    maximum_charge DECIMAL(12,2),
    
    -- Applicability
    is_domestic BOOLEAN DEFAULT TRUE,
    is_international BOOLEAN DEFAULT FALSE,
    
    -- Timing
    cutoff_time TIME,
    processing_days INT DEFAULT 1,
    
    is_active BOOLEAN DEFAULT TRUE,
    valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_until TIMESTAMP NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (zone_id) REFERENCES Shipping_zones(zone_id),
    FOREIGN KEY (carrier_id) REFERENCES Shipping_carriers(carrier_id),
    FOREIGN KEY (service_id) REFERENCES Shipping_services(service_id),
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    INDEX idx_rates_active (is_active, valid_from, valid_until)
);

-- 4. Advanced Order Fulfillment
CREATE TABLE Order_fulfillment_routes (
    route_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    order_id BINARY(16) NOT NULL,
    fulfillment_center_id BINARY(16) NOT NULL,
    shipping_rate_id BINARY(16) NOT NULL,
    
    -- Route Status
    route_status ENUM('pending', 'allocated', 'picking', 'packing', 'ready_to_ship', 'shipped') DEFAULT 'pending',
    
    -- Shipping Details
    estimated_ship_date DATE,
    actual_ship_date TIMESTAMP NULL,
    estimated_delivery_date DATE,
    
    -- Package Details
    package_count INT DEFAULT 1,
    total_weight_kg DECIMAL(8,3),
    package_dimensions JSON,
    
    -- Cost Details
    shipping_cost DECIMAL(12,2),
    insurance_cost DECIMAL(12,2) DEFAULT 0,
    handling_cost DECIMAL(12,2) DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (order_id) REFERENCES Orders(order_id),
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    FOREIGN KEY (shipping_rate_id) REFERENCES Shipping_rates(rate_id),
    INDEX idx_route_status (route_status),
    INDEX idx_route_order (order_id)
);

CREATE TABLE Fulfillment_items (
    fulfillment_item_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    route_id BINARY(16) NOT NULL,
    order_item_id BINARY(16) NOT NULL,
    quantity_to_fulfill INT NOT NULL,
    quantity_fulfilled INT DEFAULT 0,
    location_code VARCHAR(100), -- Warehouse location (A1-B2-C3)
    
    -- Inventory Source
    inventory_source ENUM('on_hand', 'transfer', 'dropship') DEFAULT 'on_hand',
    source_location_id BINARY(16) NULL,
    
    status ENUM('pending', 'allocated', 'picked', 'packed', 'shipped') DEFAULT 'pending',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (route_id) REFERENCES Order_fulfillment_routes(route_id) ON DELETE CASCADE,
    FOREIGN KEY (order_item_id) REFERENCES Order_items(order_item_id),
    INDEX idx_fulfillment_status (status)
);

-- 5. Package & Shipment Management
CREATE TABLE Shipments (
    shipment_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    route_id BINARY(16) NOT NULL,
    shipment_number VARCHAR(100) UNIQUE NOT NULL,
    
    -- Carrier Information
    carrier_id BINARY(16) NOT NULL,
    service_id BINARY(16) NOT NULL,
    tracking_number VARCHAR(100),
    
    -- Package Details
    package_weight_kg DECIMAL(8,3),
    package_length_cm DECIMAL(8,2),
    package_width_cm DECIMAL(8,2),
    package_height_cm DECIMAL(8,2),
    packaging_type VARCHAR(100),
    
    -- Shipping Labels
    label_url VARCHAR(500),
    label_data LONGBLOB, -- PDF label storage
    commercial_invoice_url VARCHAR(500),
    
    -- Status Tracking
    shipment_status ENUM('label_created', 'picked_up', 'in_transit', 'out_for_delivery', 'delivered', 'exception') DEFAULT 'label_created',
    shipped_at TIMESTAMP NULL,
    delivered_at TIMESTAMP NULL,
    
    -- Customs (International)
    customs_value DECIMAL(12,2),
    customs_description TEXT,
    hs_code VARCHAR(100),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (route_id) REFERENCES Order_fulfillment_routes(route_id),
    FOREIGN KEY (carrier_id) REFERENCES Shipping_carriers(carrier_id),
    FOREIGN KEY (service_id) REFERENCES Shipping_services(service_id),
    INDEX idx_shipment_tracking (tracking_number),
    INDEX idx_shipment_status (shipment_status)
);

CREATE TABLE Shipment_packages (
    package_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    shipment_id BINARY(16) NOT NULL,
    package_number INT DEFAULT 1, -- 1 of 3, 2 of 3, etc.
    tracking_number VARCHAR(100),
    
    -- Dimensions
    weight_kg DECIMAL(8,3),
    length_cm DECIMAL(8,2),
    width_cm DECIMAL(8,2),
    height_cm DECIMAL(8,2),
    
    label_url VARCHAR(500),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (shipment_id) REFERENCES Shipments(shipment_id) ON DELETE CASCADE,
    INDEX idx_package_tracking (tracking_number)
);

CREATE TABLE Package_items (
    package_id BINARY(16) NOT NULL,
    fulfillment_item_id BINARY(16) NOT NULL,
    quantity INT NOT NULL,
    
    PRIMARY KEY (package_id, fulfillment_item_id),
    FOREIGN KEY (package_id) REFERENCES Shipment_packages(package_id) ON DELETE CASCADE,
    FOREIGN KEY (fulfillment_item_id) REFERENCES Fulfillment_items(fulfillment_item_id)
);

-- 6. Tracking & Delivery Management
CREATE TABLE Tracking_events (
    event_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    shipment_id BINARY(16) NOT NULL,
    event_date TIMESTAMP NOT NULL,
    event_timezone VARCHAR(50) DEFAULT 'UTC',
    
    -- Event Details
    event_code VARCHAR(100), -- Carrier-specific event codes
    event_description VARCHAR(255),
    event_location VARCHAR(255),
    event_city VARCHAR(100),
    event_state VARCHAR(100),
    event_postal_code VARCHAR(20),
    event_country CHAR(2),
    
    -- Status Impact
    status_category ENUM('pre_transit', 'in_transit', 'out_for_delivery', 'delivered', 'exception') DEFAULT 'in_transit',
    is_exception BOOLEAN DEFAULT FALSE,
    exception_description TEXT,
    
    -- Additional Data
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    carrier_metadata JSON,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (shipment_id) REFERENCES Shipments(shipment_id) ON DELETE CASCADE,
    INDEX idx_tracking_shipment (shipment_id, event_date),
    INDEX idx_tracking_events (event_date)
);

CREATE TABLE Delivery_attempts (
    attempt_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    shipment_id BINARY(16) NOT NULL,
    attempt_number INT DEFAULT 1,
    attempt_date DATE NOT NULL,
    attempt_time TIME,
    attempt_status ENUM('successful', 'failed', 'rescheduled') DEFAULT 'failed',
    
    -- Failure Reasons
    failure_reason ENUM('no_one_home', 'business_closed', 'incorrect_address', 'refused', 'weather', 'other'),
    failure_notes TEXT,
    
    -- Reschedule Information
    rescheduled_date DATE,
    rescheduled_notes TEXT,
    
    -- Driver Information
    driver_name VARCHAR(255),
    driver_notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (shipment_id) REFERENCES Shipments(shipment_id) ON DELETE CASCADE,
    INDEX idx_delivery_attempts (shipment_id, attempt_date)
);

-- 7. Warehouse Management System (WMS) Integration
CREATE TABLE Warehouse_locations (
    location_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    fulfillment_center_id BINARY(16) NOT NULL,
    location_code VARCHAR(50) NOT NULL, -- A1, B2, C3, etc.
    location_type ENUM('shelf', 'bin', 'pallet', 'bulk', 'receiving', 'shipping', 'quarantine') DEFAULT 'shelf',
    
    -- Location Properties
    zone_code VARCHAR(50),
    aisle_code VARCHAR(50),
    bay_code VARCHAR(50),
    level_code VARCHAR(50),
    
    -- Capacity
    max_weight_kg DECIMAL(8,3),
    max_volume_cubic_cm DECIMAL(12,2),
    current_utilization DECIMAL(5,2) DEFAULT 0, -- percentage
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_overflow BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    UNIQUE KEY unique_location_code (fulfillment_center_id, location_code),
    INDEX idx_location_type (location_type)
);

CREATE TABLE Location_inventory (
    location_inventory_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    location_id BINARY(16) NOT NULL,
    product_id BINARY(16) NOT NULL,
    variant_id BINARY(16) NULL,
    
    quantity_available INT NOT NULL DEFAULT 0,
    quantity_allocated INT NOT NULL DEFAULT 0,
    quantity_on_hold INT NOT NULL DEFAULT 0,
    
    -- Replenishment
    reorder_point INT DEFAULT 0,
    max_capacity INT,
    
    -- Batch Information (for FIFO)
    batch_number VARCHAR(100),
    received_date DATE,
    expiration_date DATE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (location_id) REFERENCES Warehouse_locations(location_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id),
    FOREIGN KEY (variant_id) REFERENCES Product_variants(variant_id),
    UNIQUE KEY unique_location_product (location_id, product_id, variant_id),
    INDEX idx_location_inventory (product_id, variant_id)
);

-- 8. Pick, Pack, and Ship Operations
CREATE TABLE Pick_lists (
    pick_list_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    fulfillment_center_id BINARY(16) NOT NULL,
    pick_list_number VARCHAR(100) UNIQUE NOT NULL,
    
    -- Assignment
    assigned_to BINARY(16) NULL, -- staff user
    assigned_at TIMESTAMP NULL,
    
    -- Status
    pick_status ENUM('pending', 'assigned', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    
    -- Timing
    due_date DATE,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    
    -- Performance
    total_items INT DEFAULT 0,
    total_locations INT DEFAULT 0,
    estimated_duration_minutes INT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    INDEX idx_pick_status (pick_status),
    INDEX idx_pick_due_date (due_date)
);

CREATE TABLE Pick_list_items (
    pick_item_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    pick_list_id BINARY(16) NOT NULL,
    fulfillment_item_id BINARY(16) NOT NULL,
    location_id BINARY(16) NOT NULL,
    
    quantity_to_pick INT NOT NULL,
    quantity_picked INT DEFAULT 0,
    
    -- Pick Sequence
    sequence_order INT DEFAULT 0,
    zone_code VARCHAR(50),
    
    -- Status
    pick_status ENUM('pending', 'picked', 'short', 'damaged') DEFAULT 'pending',
    
    -- Actual Pick
    actual_location_id BINARY(16) NULL,
    picked_at TIMESTAMP NULL,
    picker_notes TEXT,
    
    FOREIGN KEY (pick_list_id) REFERENCES Pick_lists(pick_list_id) ON DELETE CASCADE,
    FOREIGN KEY (fulfillment_item_id) REFERENCES Fulfillment_items(fulfillment_item_id),
    FOREIGN KEY (location_id) REFERENCES Warehouse_locations(location_id),
    INDEX idx_pick_sequence (pick_list_id, sequence_order)
);

CREATE TABLE Packing_stations (
    station_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    fulfillment_center_id BINARY(16) NOT NULL,
    station_code VARCHAR(50) NOT NULL,
    station_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Equipment
    has_scale BOOLEAN DEFAULT FALSE,
    has_printer BOOLEAN DEFAULT FALSE,
    supported_package_sizes JSON,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    UNIQUE KEY unique_station_code (fulfillment_center_id, station_code)
);

CREATE TABLE Packing_sessions (
    session_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    station_id BINARY(16) NOT NULL,
    route_id BINARY(16) NOT NULL,
    packed_by BINARY(16) NOT NULL, -- staff user
    
    -- Package Details
    package_weight_kg DECIMAL(8,3),
    package_length_cm DECIMAL(8,2),
    package_width_cm DECIMAL(8,2),
    package_height_cm DECIMAL(8,2),
    
    -- Materials Used
    box_type VARCHAR(100),
    packaging_materials JSON, -- ['bubble_wrap', 'void_fill']
    
    -- Quality Check
    quality_check_performed BOOLEAN DEFAULT FALSE,
    quality_check_passed BOOLEAN DEFAULT FALSE,
    quality_notes TEXT,
    
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    
    FOREIGN KEY (station_id) REFERENCES Packing_stations(station_id),
    FOREIGN KEY (route_id) REFERENCES Order_fulfillment_routes(route_id),
    INDEX idx_packing_sessions (completed_at)
);

-- 9. Returns & Reverse Logistics
CREATE TABLE Return_authorizations (
    return_auth_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    return_id BINARY(16) NOT NULL,
    authorization_number VARCHAR(100) UNIQUE NOT NULL,
    
    -- Return Instructions
    return_instructions TEXT,
    return_method ENUM('shipping', 'in_store', 'pickup') DEFAULT 'shipping',
    preferred_carrier VARCHAR(100),
    
    -- Restocking
    restocking_fee_percentage DECIMAL(5,2) DEFAULT 0,
    requires_inspection BOOLEAN DEFAULT TRUE,
    
    -- Authorization Details
    authorized_by BINARY(16) NOT NULL, -- staff user
    authorized_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_until TIMESTAMP,
    
    FOREIGN KEY (return_id) REFERENCES Returns(return_id),
    INDEX idx_return_auth_number (authorization_number)
);

CREATE TABLE Return_fulfillments (
    return_fulfillment_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    return_id BINARY(16) NOT NULL,
    
    -- Receiving Details
    received_at_center_id BINARY(16) NULL,
    received_by BINARY(16) NULL, -- staff user
    received_at TIMESTAMP NULL,
    
    -- Condition Assessment
    overall_condition ENUM('like_new', 'opened', 'used', 'damaged', 'defective') DEFAULT 'like_new',
    condition_notes TEXT,
    
    -- Disposition
    disposition ENUM('restock', 'refurbish', 'liquidate', 'destroy', 'return_to_supplier') DEFAULT 'restock',
    disposition_notes TEXT,
    
    -- Restocking
    restocked_at TIMESTAMP NULL,
    restocked_quantity INT DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (return_id) REFERENCES Returns(return_id),
    FOREIGN KEY (received_at_center_id) REFERENCES Fulfillment_centers(center_id),
    INDEX idx_return_fulfillment_status (received_at)
);

-- 10. Fulfillment Performance & Analytics
CREATE TABLE Fulfillment_metrics (
    metric_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    fulfillment_center_id BINARY(16) NOT NULL,
    metric_date DATE NOT NULL,
    metric_type VARCHAR(50) NOT NULL, -- 'order_volume', 'pick_rate', 'pack_rate'
    
    -- Values
    actual_value DECIMAL(12,2),
    target_value DECIMAL(12,2),
    unit VARCHAR(50), -- 'orders', 'items_per_hour'
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    UNIQUE KEY unique_metric (fulfillment_center_id, metric_date, metric_type),
    INDEX idx_metrics_date (metric_date)
);

CREATE TABLE Fulfillment_exceptions (
    exception_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    route_id BINARY(16) NULL,
    fulfillment_center_id BINARY(16) NOT NULL,
    
    -- Exception Details
    exception_type ENUM('stockout', 'damaged', 'incorrect_sku', 'pick_error', 'pack_error', 'ship_error') NOT NULL,
    exception_severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    exception_description TEXT,
    
    -- Resolution
    resolved_by BINARY(16) NULL, -- staff user
    resolved_at TIMESTAMP NULL,
    resolution_notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (route_id) REFERENCES Order_fulfillment_routes(route_id),
    FOREIGN KEY (fulfillment_center_id) REFERENCES Fulfillment_centers(center_id),
    INDEX idx_exception_status (resolved_at),
    INDEX idx_exception_severity (exception_severity)
);

-- 11. Shipping Insurance & Claims
CREATE TABLE Shipping_insurance_policies (
    policy_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    shipment_id BINARY(16) NOT NULL,
    insurance_provider VARCHAR(255),
    policy_number VARCHAR(100),
    insured_value DECIMAL(12,2) NOT NULL,
    premium_amount DECIMAL(12,2) NOT NULL,
    coverage_type ENUM('carrier', 'third_party', 'self_insured') DEFAULT 'carrier',
    
    policy_details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (shipment_id) REFERENCES Shipments(shipment_id),
    INDEX idx_insurance_policy (policy_number)
);

CREATE TABLE Shipping_claims (
    claim_id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())),
    shipment_id BINARY(16) NOT NULL,
    policy_id BINARY(16) NOT NULL,
    
    -- Claim Details
    claim_number VARCHAR(100) UNIQUE,
    claim_type ENUM('lost', 'damaged', 'delayed', 'pilfered') NOT NULL,
    claim_amount DECIMAL(12,2) NOT NULL,
    claim_description TEXT,
    
    -- Status
    claim_status ENUM('filed', 'under_review', 'approved', 'denied', 'paid') DEFAULT 'filed',
    filed_date DATE,
    resolved_date DATE,
    
    -- Documentation
    supporting_documents JSON,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (shipment_id) REFERENCES Shipments(shipment_id),
    FOREIGN KEY (policy_id) REFERENCES Shipping_insurance_policies(policy_id),
    INDEX idx_claim_status (claim_status)
);

-- Performance Indexes for Fulfillment
CREATE INDEX idx_fulfillment_routes_dates ON Order_fulfillment_routes(estimated_ship_date, actual_ship_date);
CREATE INDEX idx_shipments_dates ON Shipments(shipped_at, delivered_at);
CREATE INDEX idx_tracking_events_shipment ON Tracking_events(shipment_id, event_date);
CREATE INDEX idx_pick_lists_dates ON Pick_lists(created_at, due_date, completed_at);
CREATE INDEX idx_location_inventory_quantities ON Location_inventory(quantity_available, quantity_allocated);