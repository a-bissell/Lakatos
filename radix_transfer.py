"""Freeze a rule learned only from the original four-pile simulator."""
from lakatos.affine_permutations import affine_fits, lift
from reset_expansion import learn


def train():
    source = learn()['model']
    if not source:
        raise ValueError('No repeating source model')
    model = lift(source)
    if model is None:
        raise ValueError('No unique universal affine lift')
    return model


if __name__ == '__main__':
    source = learn()['model']
    print('Source expressions', source)
    for token in dict.fromkeys(t for word in source for t in word if t is not None):
        print(token, 'source fits', affine_fits(token))
    print('Lifted expressions', lift(source))
