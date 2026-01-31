from flask import render_template, url_for, flash, redirect, request, Blueprint
from flask_login import current_user, login_required, login_user, logout_user

from .models import User, Car, CarHistory
from .forms import RegistrationForm, LoginForm, CarForm
from .extensions import db

main = Blueprint('main', __name__)


@main.route('/')
def index():
    '''Домашняя страница'''
    return render_template('index.html')


@main.route('/register', methods=['GET', 'POST'])
def register():
    '''Форма регистрации'''
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash(f'Пользователь "{form.username.data}" уже существует!', 'danger')
            return render_template('register.html', form=form)
        else:
            user = User(username=form.username.data, password_hash=form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Учетная запись создана!', 'success')
            return redirect(url_for('main.login'))
    return render_template('register.html', form=form)


@main.route('/login', methods=['GET', 'POST'])
def login():
    '''Форма авторизации'''
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.password_hash == form.password.data:
            login_user(user)
            flash('Авторизация успешна!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Неверный логин или пароль!', 'danger')
    return render_template('login.html', form=form)


@main.route('/logout')
def logout():
    '''Выход из учетной записи'''
    logout_user()
    flash('Выход выполнен!', 'success')
    return redirect(url_for('main.login'))


@main.route('/dashboard')
@login_required
def dashboard():
    '''Панель'''
    return render_template('dashboard.html', cars=current_user.cars)


@main.route('/add_car', methods=['GET', 'POST'])
@login_required
def add_car():
    form = CarForm()
    if form.validate_on_submit():
        car = Car(
            brand=form.brand.data,
            model=form.model.data,
            year=form.year.data,
            fuel_type=form.fuel_type.data,
            user_id=current_user.id
        )
        db.session.add(car)
        db.session.commit()
        flash('Автомобиль добавлен!', 'success')
        return redirect(url_for('main.dashboard'))
    return render_template('add_car.html', form=form)


@main.route('/delete_car/<int:car_id>', methods=['POST'])
@login_required
def delete_car(car_id):
    car = Car.query.get_or_404(car_id)
    if car.owner != current_user:
        flash('Нет доступа к чужому авто!', 'danger')
        return redirect(url_for('main.dashboard'))

    history_entry = CarHistory(
        brand=car.brand,
        model=car.model,
        year=car.year,
        fuel_type=car.fuel_type,
        created_at=car.created_at,
        deleted_by=current_user
    )
    db.session.add(history_entry)

    db.session.delete(car)
    db.session.commit()
    flash('Автомобиль перемещен в корзину!', 'success')
    return redirect(url_for('main.dashboard'))

@main.route('/trash')
@login_required
def trash():
    '''Корзина удалённых авто'''
    deleted_cars = CarHistory.query.filter_by(deleted_by=current_user).all()
    return render_template('trash.html', cars=deleted_cars)

