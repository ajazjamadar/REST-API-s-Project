from marshmallow import Schema, fields, validate


class PlainItemSchema(Schema):
    """Schema for item without nested relationships"""
    
    class Meta:
        ordered = True
        name = "PlainItem"
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(validate=validate.Length(max=500))
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    store_id = fields.Int(required=True, load_only=True)


class ItemSchema(Schema):
    """Schema for item validation and serialization with relationships"""
    
    class Meta:
        ordered = True
        name = "Item"
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(validate=validate.Length(max=500))
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    store_id = fields.Int(required=True, load_only=True)
    tags = fields.List(fields.Nested("PlainTagSchema", only=("id", "name")), dump_only=True)


class ItemUpdateSchema(Schema):
    """Schema for updating items - all fields optional"""
    
    class Meta:
        ordered = True
        # Provide a unique name to avoid naming conflicts in OpenAPI
        name = "ItemUpdate"
    
    name = fields.Str(validate=validate.Length(min=1, max=100))
    description = fields.Str(validate=validate.Length(max=500))
    price = fields.Float(validate=validate.Range(min=0.01))
    store_id = fields.Int()


class PlainTagSchema(Schema):
    """Schema for tag without nested relationships"""
    
    class Meta:
        ordered = True
        name = "PlainTag"
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    store_id = fields.Int(load_only=True)


class TagsSchema(Schema):
    """Schema for tags validation and serialization with relationships"""
    
    class Meta:
        ordered = True
        name = "Tag"
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    store_id = fields.Int(load_only=True)
    items = fields.List(fields.Nested("PlainItemSchema", only=("id", "name", "price")), dump_only=True)


class StoreSchema(Schema):
    """Schema for store validation and serialization with relationships"""
    
    class Meta:
        ordered = True
        name = "Store"
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    items = fields.List(fields.Nested("PlainItemSchema", only=("id", "name", "price")), dump_only=True)
    tags = fields.List(fields.Nested("PlainTagSchema", only=("id", "name")), dump_only=True)


class PlainStoreSchema(Schema):
    """Schema for store validation and serialization"""
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))

class TagAndItemsSchema(Schema):
    """Schema for tag with associated items"""
    
    class Meta:
        ordered = True
        name = "TagWithItems"
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    items = fields.List(fields.Nested("PlainItemSchema", only=("id", "name", "price")), dump_only=True)


class UserSchema(Schema):
    """Schema for user registration and full serialization"""
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=False, allow_none=True)
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=6, max=128))
    
    # Additional user information
    first_name = fields.Str(required=False, allow_none=True, validate=validate.Length(max=50))
    last_name = fields.Str(required=False, allow_none=True, validate=validate.Length(max=50))
    full_name = fields.Str(dump_only=True)
    
    # Status fields
    is_active = fields.Boolean(dump_only=True)
    is_admin = fields.Boolean(dump_only=True)
    
    # Timestamps
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    last_login = fields.DateTime(dump_only=True)


class UserRegisterSchema(Schema):
    """Schema for user registration - minimal required fields"""
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=False, allow_none=True)
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=6, max=128))
    first_name = fields.Str(required=False, allow_none=True, validate=validate.Length(max=50))
    last_name = fields.Str(required=False, allow_none=True, validate=validate.Length(max=50))


class UserLoginSchema(Schema):
    """Schema for user login"""
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)


class UserUpdateSchema(Schema):
    """Schema for updating user information - all fields optional"""
    email = fields.Email(required=False, allow_none=True)
    first_name = fields.Str(required=False, allow_none=True, validate=validate.Length(max=50))
    last_name = fields.Str(required=False, allow_none=True, validate=validate.Length(max=50))
    password = fields.Str(required=False, load_only=True, validate=validate.Length(min=6, max=128))


class UserPublicSchema(Schema):
    """Schema for public user information (no sensitive data)"""
    id = fields.Int(dump_only=True)
    username = fields.Str(dump_only=True)
    full_name = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True)